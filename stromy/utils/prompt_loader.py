import logging
import ast
import importlib.util
from pathlib import Path
from typing import List, Optional, Any, Dict, Set
from pydantic import BaseModel
from langchain_core.prompts.chat import ChatPromptTemplate

logger = logging.getLogger(__name__)


# Safe AST node types for response format validation
SAFE_AST_NODES: Set[type] = {
    ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef,
    ast.Return, ast.Assign, ast.AnnAssign, ast.AugAssign,
    ast.For, ast.AsyncFor, ast.While, ast.If, ast.With, ast.AsyncWith,
    ast.Raise, ast.Try, ast.Assert, ast.Import, ast.ImportFrom,
    ast.Global, ast.Nonlocal, ast.Expr, ast.Pass, ast.Break, ast.Continue,
    ast.BoolOp, ast.NamedExpr, ast.BinOp, ast.UnaryOp, ast.Lambda,
    ast.IfExp, ast.Dict, ast.Set, ast.ListComp, ast.SetComp,
    ast.DictComp, ast.GeneratorExp, ast.Await, ast.Yield, ast.YieldFrom,
    ast.Compare, ast.Call, ast.FormattedValue, ast.JoinedStr,
    ast.Constant, ast.Attribute, ast.Subscript, ast.Starred,
    ast.Name, ast.List, ast.Tuple, ast.Slice,
    ast.Load, ast.Store, ast.Del,
    ast.And, ast.Or,
    ast.Add, ast.Sub, ast.Mult, ast.MatMult, ast.Div, ast.Mod,
    ast.Pow, ast.LShift, ast.RShift, ast.BitOr, ast.BitXor, ast.BitAnd,
    ast.FloorDiv, ast.Invert, ast.Not, ast.UAdd, ast.USub,
    ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.Is, ast.IsNot, ast.In, ast.NotIn,
    ast.comprehension, ast.ExceptHandler, ast.arguments,
    ast.arg, ast.keyword, ast.alias, ast.withitem
}

# Allowed import modules for response format files
ALLOWED_IMPORTS: Set[str] = {
    'typing', 'pydantic', 'datetime', 'enum', 'decimal', 'uuid',
    'typing_extensions', 'collections', 'dataclasses'
}

# Dangerous function calls to reject
DANGEROUS_CALLS: Set[str] = {
    'exec', 'eval', 'compile', '__import__', 'open', 'input',
    'getattr', 'setattr', 'delattr', 'hasattr', 'globals', 'locals',
    'vars', 'dir', 'breakpoint', 'exit', 'quit'
}


def _validate_ast_safety(tree: ast.AST, filename: str) -> bool:
    """
    Validate that an AST tree contains only safe operations.
    
    Args:
        tree: AST tree to validate
        filename: Filename for error reporting
        
    Returns:
        True if safe, False otherwise
    """
    for node in ast.walk(tree):
        # Check for unsafe node types
        if type(node) not in SAFE_AST_NODES:
            logger.error(f"Unsafe AST node type {type(node).__name__} found in {filename}")
            return False
            
        # Check for dangerous imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ALLOWED_IMPORTS:
                    logger.error(f"Disallowed import '{alias.name}' found in {filename}")
                    return False
                    
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module not in ALLOWED_IMPORTS:
                logger.error(f"Disallowed import from '{node.module}' found in {filename}")
                return False
                
        # Check for dangerous function calls
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in DANGEROUS_CALLS:
                logger.error(f"Dangerous function call '{node.func.id}' found in {filename}")
                return False
            elif isinstance(node.func, ast.Attribute) and node.func.attr in DANGEROUS_CALLS:
                logger.error(f"Dangerous method call '{node.func.attr}' found in {filename}")
                return False
                
    return True


class Prompt(BaseModel):
    """Individual prompt with template, keys, and response format."""
    prompt_template: ChatPromptTemplate
    keys: List[str]
    response_format: Any  # BaseModel class, not instance
    prompt_variables: Dict[str, Any] = {}  # Template variables from config.yaml

    class Config:
        arbitrary_types_allowed = True


def _load_response_format_from_file(response_format_path: Path) -> Optional[BaseModel]:
    """
    Dynamically import and extract BaseModel from response_format.py file.
    Validates file safety using AST parsing before execution.
    
    Args:
        response_format_path: Path to the response_format.py file
        
    Returns:
        BaseModel class or None if not found/invalid
    """
    if not response_format_path.exists():
        logger.warning(f"Response format file not found: {response_format_path}")
        return None
    
    try:
        # Read and parse file content for safety validation
        with open(response_format_path, 'r', encoding='utf-8') as f:
            file_content = f.read()
        
        # Parse AST and validate safety
        try:
            tree = ast.parse(file_content, filename=str(response_format_path))
        except SyntaxError as e:
            logger.error(f"Syntax error in {response_format_path}: {e}")
            return None
            
        if not _validate_ast_safety(tree, str(response_format_path)):
            logger.error(f"Security validation failed for {response_format_path}")
            return None
            
        logger.info(f"AST validation passed for {response_format_path}")
        
        # Safe to proceed with dynamic loading
        spec = importlib.util.spec_from_file_location("response_format", response_format_path)
        if spec is None or spec.loader is None:
            logger.error(f"Could not load spec for {response_format_path}")
            return None
            
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Find all BaseModel subclasses in the module and return the last one
        base_models = []
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                issubclass(attr, BaseModel) and 
                attr != BaseModel):
                base_models.append((attr_name, attr))
        
        if base_models:
            # Return the last BaseModel found (typically the main schema)
            last_name, last_class = base_models[-1]
            logger.info(f"Found {len(base_models)} BaseModel classes, using last one: {last_name}")
            return last_class
                
        logger.warning(f"No BaseModel subclass found in {response_format_path}")
        return None
        
    except Exception as e:
        logger.error(f"Error loading response format from {response_format_path}: {str(e)}")
        return None


def _load_template_variables_from_settings(settings_config: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Load template variables from config.yaml configuration.
    
    Args:
        settings_config: Settings configuration containing template_variables
        
    Returns:
        Dictionary of template variables or empty dict if not found
    """
    if not settings_config:
        logger.debug("No settings configuration provided")
        return {}
    
    if 'prompts' not in settings_config:
        logger.debug("No prompts section found in settings configuration")
        return {}
    
    template_variables = settings_config['prompts'].get('template_variables', {})
    if template_variables:
        logger.info(f"Loaded {len(template_variables)} template variables from config.yaml")
        logger.debug(f"Template variables: {list(template_variables.keys())}")
    else:
        logger.debug("No template_variables found in config.yaml")
    
    return template_variables


def _create_prompt_from_folder(prompt_folder_path: Path, prompt_variables: Dict[str, Any] = None) -> Optional[Prompt]:
    """
    Create a Prompt object from a single prompt folder.
    
    Args:
        prompt_folder_path: Path to folder containing system.txt, human.txt, response_format.py
        prompt_variables: Dictionary of template variables from config.yaml
        
    Returns:
        Prompt object or None if creation fails
    """
    system_path = prompt_folder_path / "system.txt"
    human_path = prompt_folder_path / "human.txt"
    response_format_path = prompt_folder_path / "response_format.py"
    
    # Check required files exist
    if not system_path.exists():
        logger.error(f"System prompt file not found: {system_path}")
        return None
        
    if not human_path.exists():
        logger.error(f"Human prompt file not found: {human_path}")
        return None
    
    try:
        # Read template files and create prompt template
        with open(system_path, 'r', encoding='utf-8') as f:
            system_content = f.read()
        
        with open(human_path, 'r', encoding='utf-8') as f:
            human_content = f.read()
        
        # Create ChatPromptTemplate from the content
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", system_content),
            ("human", human_content)
        ])
        
        # Extract template variables
        keys = prompt_template.input_variables
        logger.info(f"Extracted {len(keys)} template variables: {keys}")
        
        # Load response format
        response_format = _load_response_format_from_file(response_format_path)
        if response_format is None:
            logger.warning(f"No response format found for {prompt_folder_path.name}, using default BaseModel")
            response_format = BaseModel
        
        return Prompt(
            prompt_template=prompt_template,
            keys=keys,
            response_format=response_format,
            prompt_variables=prompt_variables or {}
        )
        
    except Exception as e:
        logger.error(f"Error creating prompt from {prompt_folder_path}: {str(e)}")
        return None


def load_prompts_from_folder(folder_path: str, settings_config: Dict[str, Any] = None) -> Dict[str, Prompt]:
    """
    Load prompts from a folder structure containing prompt subdirectories.
    
    Expected structure:
    folder_path/
    ├── a_prompt/
    │   ├── human.txt
    │   ├── system.txt
    │   └── response_format.py
    ├── b_prompt/
    │   ├── human.txt
    │   ├── system.txt
    │   └── response_format.py
    
    Args:
        folder_path: Path to folder containing prompt subdirectories
        settings_config: Optional settings configuration containing template_variables
        
    Returns:
        Dictionary mapping prompt folder names to Prompt objects
        
    Raises:
        ValueError: If folder_path is invalid or doesn't exist
    """
    if not folder_path:
        raise ValueError("folder_path cannot be empty")
    
    base_path = Path(folder_path)
    if not base_path.exists():
        raise ValueError(f"Folder path does not exist: {folder_path}")
    
    if not base_path.is_dir():
        raise ValueError(f"Path is not a directory: {folder_path}")
    
    logger.info(f"Loading prompts from folder: {folder_path}")
    
    # Load template variables from config.yaml
    prompt_variables = _load_template_variables_from_settings(settings_config)
    
    prompts = {}
    
    # Find all subdirectories that could contain prompts
    prompt_folders = [d for d in base_path.iterdir() if d.is_dir()]
    
    # Sort to ensure consistent ordering (a_prompt, b_prompt, etc.)
    prompt_folders.sort()
    
    for prompt_folder in prompt_folders:
        logger.info(f"Processing prompt folder: {prompt_folder.name}")
        
        prompt = _create_prompt_from_folder(prompt_folder, prompt_variables)
        if prompt is not None:
            prompts[prompt_folder.name] = prompt
            logger.info(f"Successfully loaded prompt from: {prompt_folder.name}")
        else:
            logger.warning(f"Failed to load prompt from: {prompt_folder.name}")
    
    logger.info(f"Loaded {len(prompts)} prompts total")
    
    return prompts