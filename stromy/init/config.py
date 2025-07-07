"""Configuration management for stromy initialization."""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


@dataclass
class ProjectConfig:
    """Configuration for project structure creation."""
    
    # Basic project settings
    project_name: str
    base_folder: str = "."
    number_of_prompts: int = 1
    
    # Directory structure
    base_directories: List[str] = field(default_factory=lambda: [
        'input_raw',
        'input_loaded',
        'output',
        'intermediate_output',
        'db',
    ])
    
    # Prompt configuration
    prompt_subdirectories: List[str] = field(default_factory=lambda: [
        'content',
        'context'
    ])
    
    # Template configuration
    template_directory: Optional[str] = None
    custom_templates: Dict[str, str] = field(default_factory=dict)
    
    # File encoding
    encoding: str = 'utf-8'
    
    # Logging configuration
    log_level: str = 'INFO'
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not self.project_name:
            raise ValueError("project_name cannot be empty")
        
        if self.number_of_prompts < 1:
            raise ValueError("number_of_prompts must be at least 1")
        
        # Set default template directory if not provided
        if self.template_directory is None:
            self.template_directory = str(Path(__file__).parent / 'templates')
    
    @property
    def root_path(self) -> Path:
        """Get the root path for the project."""
        return Path(self.base_folder) / self.project_name
    
    @property
    def templates_path(self) -> Path:
        """Get the templates directory path."""
        return Path(self.template_directory)
    
    def get_prompt_directories(self) -> List[str]:
        """Generate list of prompt directories to create."""
        directories = []
        for i in range(self.number_of_prompts):
            prompt_letter = chr(97 + i)  # 97 is ASCII for 'a'
            for subdir in self.prompt_subdirectories:
                directories.append(str(Path('prompts') / f'{prompt_letter}_prompt' / subdir))
        return directories
    
    def get_all_directories(self) -> List[str]:
        """Get all directories to create."""
        return self.base_directories + self.get_prompt_directories()
    
    def get_template_files(self) -> List[tuple[str, Path]]:
        """Get list of template files to create."""
        files = []
        
        # Add main settings file
        files.append((
            'settings.yaml',
            self.templates_path / 'settings.yaml'
        ))
        
        # Add prompt template files
        for i in range(self.number_of_prompts):
            prompt_letter = chr(97 + i)
            template_letter = '1'  # Use '1_prompt' template for all prompts
            
            template_base = self.templates_path / 'prompts' / f'{template_letter}_prompt'
            prompt_base = Path('prompts') / f'{prompt_letter}_prompt'
            
            files.extend([
                (str(prompt_base / 'Schema.py'), template_base / 'Schema.py'),
                (str(prompt_base / 'content' / 'system.txt'), template_base / 'content' / 'system.txt'),
                (str(prompt_base / 'content' / 'human.txt'), template_base / 'content' / 'human.txt'),
                (str(prompt_base / 'context' / 'system.txt'), template_base / 'context' / 'system.txt'),
                (str(prompt_base / 'context' / 'human.txt'), template_base / 'context' / 'human.txt')
            ])
        
        return files
    
    def validate_base_folder(self) -> None:
        """Validate that the base folder exists and is writable."""
        base_path = Path(self.base_folder)
        
        if not base_path.exists():
            raise ValueError(f"Base folder does not exist: {self.base_folder}")
        
        if not base_path.is_dir():
            raise ValueError(f"Base path is not a directory: {self.base_folder}")
        
        # Check if we can write to the base folder
        try:
            test_file = base_path / '.stromy_test'
            test_file.touch()
            test_file.unlink()
        except OSError as e:
            raise OSError(f"Cannot write to base folder {self.base_folder}: {e}")
    
    def validate_templates(self) -> None:
        """Validate that template files exist."""
        missing_templates = []
        
        for _, template_path in self.get_template_files():
            if not template_path.exists():
                missing_templates.append(str(template_path))
        
        if missing_templates:
            logger.warning(f"Missing template files: {missing_templates}")
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'ProjectConfig':
        """Create ProjectConfig from dictionary."""
        return cls(**config_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert ProjectConfig to dictionary."""
        return {
            'project_name': self.project_name,
            'base_folder': self.base_folder,
            'number_of_prompts': self.number_of_prompts,
            'base_directories': self.base_directories,
            'prompt_subdirectories': self.prompt_subdirectories,
            'template_directory': self.template_directory,
            'custom_templates': self.custom_templates,
            'encoding': self.encoding,
            'log_level': self.log_level
        }


@dataclass
class DocumentProcessorConfig:
    """Configuration for document processing."""
    
    input_folder: str
    output_folder: str
    do_ocr: bool = False
    recursive: bool = False
    do_splits: bool = False
    do_chunks: bool = False
    do_documents: bool = False
    encoding: str = 'utf-8'
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not self.input_folder or not self.output_folder:
            raise ValueError("input_folder and output_folder cannot be empty")
    
    @property
    def input_path(self) -> Path:
        """Get input folder as Path object."""
        return Path(self.input_folder)
    
    @property
    def output_path(self) -> Path:
        """Get output folder as Path object."""
        return Path(self.output_folder)
    
    def validate(self) -> None:
        """Validate the configuration."""
        if not self.input_path.exists():
            raise ValueError(f"Input folder does not exist: {self.input_folder}")
        
        if not self.input_path.is_dir():
            raise ValueError(f"Input path is not a directory: {self.input_folder}")


def load_config_from_file(config_path: str) -> ProjectConfig:
    """Load configuration from a file."""
    import yaml
    
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_file, 'r', encoding='utf-8') as f:
        config_dict = yaml.safe_load(f)
    
    return ProjectConfig.from_dict(config_dict)


def save_config_to_file(config: ProjectConfig, config_path: str) -> None:
    """Save configuration to a file."""
    import yaml
    
    config_file = Path(config_path)
    config_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_file, 'w', encoding='utf-8') as f:
        yaml.dump(config.to_dict(), f, default_flow_style=False, indent=2)