import logging
import ast
import asyncio
import importlib.util
from pathlib import Path
from typing import List, Optional, Any, Dict, Set
from pydantic import BaseModel
from langchain_core.prompts.chat import ChatPromptTemplate

logger = logging.getLogger(__name__)


async def _async_read_file(file_path: Path) -> str:
    """Async file reader using asyncio.to_thread."""
    def _read_file():
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    return await asyncio.to_thread(_read_file)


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


async def _load_response_format_from_file(response_format_path: Path) -> Optional[BaseModel]:
    """
    Dynamically import and extract BaseModel from response_format.py file.
    Validates file safety using AST parsing before execution.
    
    Args:
        response_format_path: Path to the response_format.py file
        
    Returns:
        BaseModel class or None if not found/invalid
    """
    if not response_format_path.exists():
        logger.info(f"Response format file not found: {response_format_path}")
        return None
    
    try:
        # Read and parse file content for safety validation
        file_content = await _async_read_file(response_format_path)
        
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


def _load_template_variables_from_config(config: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Load template variables from config.yaml configuration.
    
    Args:
        config: Configuration containing template_variables
        
    Returns:
        Dictionary of template variables or empty dict if not found
    """
    if not config:
        logger.debug("No configuration provided")
        return {}
    
    if 'prompts' not in config:
        logger.debug("No prompts section found in configuration")
        return {}
    
    template_variables = config['prompts'].get('template_variables', {})
    if template_variables:
        logger.info(f"Loaded {len(template_variables)} template variables from config.yaml")
        logger.debug(f"Template variables: {list(template_variables.keys())}")
    else:
        logger.debug("No template_variables found in config.yaml")
    
    return template_variables


async def _create_prompt_from_folder(prompt_folder_path: Path, prompt_variables: Dict[str, Any] = None) -> Optional[Prompt]:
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
    
    # Check required files exist (system.txt is required)
    if not system_path.exists():
        logger.error(f"System prompt file not found: {system_path}")
        return None
        
    # human.txt is optional
    if not human_path.exists():
        logger.info(f"Human prompt file not found (optional): {human_path}")
        human_path = None
    
    try:
        # Read template files and create prompt template
        system_content = await _async_read_file(system_path)
        
        # Create messages list starting with system
        messages = [("system", system_content)]
        
        # Add human message if file exists
        if human_path is not None:
            human_content = await _async_read_file(human_path)
            messages.append(("human", human_content))
        
        # Create ChatPromptTemplate from the messages
        prompt_template = ChatPromptTemplate.from_messages(messages)
        
        # Extract template variables
        keys = prompt_template.input_variables
        logger.info(f"Extracted {len(keys)} template variables: {keys}")
        
        # Load response format
        response_format = await _load_response_format_from_file(response_format_path)
        if response_format is None:
            logger.info(f"No response format found for {prompt_folder_path.name}, using default BaseModel")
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


async def load_all_prompts_from_subfolders(folder_path: str, config: Dict[str, Any] = None) -> Dict[str, Prompt]:
    """
    Simple utility to load all prompts from subfolders.
    
    Each subfolder represents a prompt purpose (e.g., "search", "deep_search", "browse").
    Each subfolder contains:
    - system.txt (required)
    - human.txt (optional)
    - response_format.py (optional)
    
    Args:
        folder_path: Path to folder containing prompt subfolders
        config: Optional settings configuration containing template_variables
        
    Returns:
        Dictionary mapping prompt names to Prompt objects
        
    Example:
        prompts = load_all_prompts_from_subfolders("./prompts")
        # Returns: {"main_prompt": Prompt(...), "search": Prompt(...), ...}
    """
    return await load_prompts_from_folder(folder_path, config)


async def load_prompts_from_folder(folder_path: str, config: Dict[str, Any] = None) -> Dict[str, Prompt]:
    """
    Load prompts from a folder structure containing prompt subdirectories.
    
    Expected structure:
    folder_path/
    ├── a_prompt/
    │   ├── human.txt (optional)
    │   ├── system.txt (required)
    │   └── response_format.py (optional)
    ├── b_prompt/
    │   ├── human.txt (optional)
    │   ├── system.txt (required)
    │   └── response_format.py (optional)
    
    Args:
        folder_path: Path to folder containing prompt subdirectories
        config: Optional settings configuration containing template_variables
        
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
    prompt_variables = _load_template_variables_from_config(config)
    
    prompts = {}
    
    # Find all subdirectories that could contain prompts
    prompt_folders = [d for d in base_path.iterdir() if d.is_dir()]
    
    # Sort to ensure consistent ordering (a_prompt, b_prompt, etc.)
    prompt_folders.sort()
    
    for prompt_folder in prompt_folders:
        logger.info(f"Processing prompt folder: {prompt_folder.name}")
        
        prompt = await _create_prompt_from_folder(prompt_folder, prompt_variables)
        if prompt is not None:
            prompts[prompt_folder.name] = prompt
            logger.info(f"Successfully loaded prompt from: {prompt_folder.name}")
        else:
            logger.warning(f"Failed to load prompt from: {prompt_folder.name}")
    
    logger.info(f"Loaded {len(prompts)} prompts total")
    
    return prompts