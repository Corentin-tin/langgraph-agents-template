import argparse
import sys
import logging
from pathlib import Path

# Import from new module structure
from ..init import (
    create_project_structure,
    preload_docs,
    ProjectConfig,
    DocumentProcessorConfig,
    load_config_from_file,
    save_config_to_file
)
from ..utils import (
    list_files_by_extension,
    get_file_type,
    get_template_paths,
    extract_template_variables,
    load_document_with_metadata
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

def cmd_init(args) -> int:
    """Handle the init subcommand."""
    try:
        if args.config:
            # Load configuration from file
            config = load_config_from_file(args.config)
            logger.info(f"Loaded configuration from {args.config}")
        else:
            # Create configuration from command line arguments
            config = ProjectConfig(
                project_name=args.name,
                base_folder=args.base_folder,
                number_of_prompts=args.number_of_prompts
            )
        
        # Validate configuration
        if args.validate or not args.skip_validation:
            config.validate_base_folder()
            config.validate_templates()
            logger.info("Configuration validation passed")
        
        # Create project structure
        if not args.dry_run:
            create_project_structure(
                config.base_folder,
                config.project_name,
                config.number_of_prompts
            )
            logger.info(f"✓ Project '{config.project_name}' created successfully")
            logger.info(f"  Location: {Path(config.base_folder) / config.project_name}")
        else:
            logger.info(f"[DRY RUN] Would create project '{config.project_name}' in {config.base_folder}")
        
        # Save configuration if requested
        if args.save_config:
            save_config_to_file(config, args.save_config)
            logger.info(f"Configuration saved to {args.save_config}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Failed to create project: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1
    
def cmd_process_docs(args) -> int:
    """Handle the process-docs subcommand."""
    try:
        if args.config:
            # Load configuration from file
            config = load_config_from_file(args.config)
            doc_config = DocumentProcessorConfig(
                input_folder=args.input or config.to_dict().get('input_folder', './input_raw'),
                output_folder=args.output or config.to_dict().get('output_folder', './input_loaded'),
                do_ocr=args.ocr,
                recursive=args.recursive,
                do_splits=args.splits,
                do_chunks=args.chunks,
                do_documents=args.documents
            )
        else:
            doc_config = DocumentProcessorConfig(
                input_folder=args.input,
                output_folder=args.output,
                do_ocr=args.ocr,
                recursive=args.recursive,
                do_splits=args.splits,
                do_chunks=args.chunks,
                do_documents=args.documents
            )
        
        # Validate configuration
        doc_config.validate()
        logger.info(f"Processing documents from {doc_config.input_folder}")
        
        if not args.dry_run:
            preload_docs(
                doc_config.input_folder,
                doc_config.output_folder,
                do_ocr=doc_config.do_ocr,
                recursive=doc_config.recursive,
                do_splits=doc_config.do_splits,
                do_chunks=doc_config.do_chunks,
                do_documents=doc_config.do_documents
            )
            logger.info(f"✓ Documents processed successfully")
        else:
            logger.info(f"[DRY RUN] Would process documents from {doc_config.input_folder}")
        
        return 0
        
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        logger.info("Install with: pip install u_loader")
        return 1
    except Exception as e:
        logger.error(f"Failed to process documents: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_utils(args) -> int:
    """Handle the utils subcommand."""
    try:
        if args.util_command == 'list-files':
            files = list_files_by_extension(
                args.folder,
                args.extensions.split(',') if args.extensions else None,
                args.recursive
            )
            for file_path in files:
                print(file_path)
                
        elif args.util_command == 'file-type':
            file_type = get_file_type(args.file_path)
            print(f"{args.file_path}: {file_type}")
            
        elif args.util_command == 'template-paths':
            system_path, human_path = get_template_paths(args.prompt_folder, args.subfolder)
            print(f"System: {system_path}")
            print(f"Human: {human_path}")
            
        elif args.util_command == 'extract-variables':
            system_path, human_path = get_template_paths(args.prompt_folder, args.subfolder)
            sys_vars, human_vars = extract_template_variables(system_path, human_path)
            print(f"System variables: {sys_vars}")
            print(f"Human variables: {human_vars}")
            
        elif args.util_command == 'load-document':
            doc = load_document_with_metadata(args.content_path, args.metadata_path)
            print(f"Content length: {len(doc.page_content)}")
            print(f"Metadata fields: {list(doc.metadata.keys())}")
            
        return 0
        
    except Exception as e:
        logger.error(f"Utility command failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def cmd_config(args) -> int:
    """Handle the config subcommand."""
    try:
        if args.config_command == 'create':
            config = ProjectConfig(
                project_name=args.name,
                base_folder=args.base_folder,
                number_of_prompts=args.number_of_prompts
            )
            save_config_to_file(config, args.output)
            logger.info(f"Configuration created: {args.output}")
            
        elif args.config_command == 'validate':
            config = load_config_from_file(args.config_file)
            config.validate_base_folder()
            config.validate_templates()
            logger.info("Configuration is valid")
            
        elif args.config_command == 'show':
            config = load_config_from_file(args.config_file)
            print(f"Project: {config.project_name}")
            print(f"Base folder: {config.base_folder}")
            print(f"Prompts: {config.number_of_prompts}")
            print(f"Directories: {len(config.get_all_directories())}")
            
        return 0
        
    except Exception as e:
        logger.error(f"Config command failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def create_parser() -> argparse.ArgumentParser:
    """Create the main argument parser with subcommands."""
    parser = argparse.ArgumentParser(
        prog='stromy',
        description='Stromy CLI - Tools for LangGraph-based AI projects',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  stromy init --name my_project --number-of-prompts 3
  stromy process-docs --input ./docs --output ./processed --recursive
  stromy utils list-files --folder ./data --extensions txt,md
  stromy config create --name my_project --output config.yaml"""
    )
    
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose output')
    parser.add_argument('--quiet', '-q', action='store_true', help='Suppress non-error output')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Init subcommand
    init_parser = subparsers.add_parser('init', help='Create project structure')
    init_parser.add_argument('--name', required=True, help='Project name')
    init_parser.add_argument('--base-folder', default='.', help='Base folder for project (default: .)')
    init_parser.add_argument('--number-of-prompts', type=int, default=1, help='Number of prompt folders')
    init_parser.add_argument('--config', help='Load configuration from YAML file')
    init_parser.add_argument('--save-config', help='Save configuration to YAML file')
    init_parser.add_argument('--dry-run', action='store_true', help='Show what would be created without creating')
    init_parser.add_argument('--skip-validation', action='store_true', help='Skip configuration validation')
    init_parser.add_argument('--validate', action='store_true', help='Only validate configuration, don\'t create')
    
    # Process-docs subcommand
    docs_parser = subparsers.add_parser('process-docs', help='Process documents')
    docs_parser.add_argument('--input', help='Input folder containing documents')
    docs_parser.add_argument('--output', help='Output folder for processed documents')
    docs_parser.add_argument('--config', help='Load configuration from YAML file')
    docs_parser.add_argument('--ocr', action='store_true', help='Enable OCR processing')
    docs_parser.add_argument('--recursive', action='store_true', help='Process subdirectories')
    docs_parser.add_argument('--splits', action='store_true', help='Split large documents')
    docs_parser.add_argument('--chunks', action='store_true', help='Create document chunks')
    docs_parser.add_argument('--documents', action='store_true', help='Create document objects')
    docs_parser.add_argument('--dry-run', action='store_true', help='Show what would be processed')
    
    # Utils subcommand
    utils_parser = subparsers.add_parser('utils', help='Utility functions')
    utils_subparsers = utils_parser.add_subparsers(dest='util_command', help='Utility commands')
    
    # Utils: list-files
    list_parser = utils_subparsers.add_parser('list-files', help='List files by extension')
    list_parser.add_argument('--folder', required=True, help='Folder to search')
    list_parser.add_argument('--extensions', help='Comma-separated file extensions')
    list_parser.add_argument('--recursive', action='store_true', help='Search recursively')
    
    # Utils: file-type
    type_parser = utils_subparsers.add_parser('file-type', help='Get file type')
    type_parser.add_argument('file_path', help='Path to file')
    
    # Utils: template-paths
    template_parser = utils_subparsers.add_parser('template-paths', help='Get template paths')
    template_parser.add_argument('--prompt-folder', required=True, help='Prompt folder')
    template_parser.add_argument('--subfolder', default='content', help='Template subfolder')
    
    # Utils: extract-variables
    vars_parser = utils_subparsers.add_parser('extract-variables', help='Extract template variables')
    vars_parser.add_argument('--prompt-folder', required=True, help='Prompt folder')
    vars_parser.add_argument('--subfolder', default='content', help='Template subfolder')
    
    # Utils: load-document
    doc_parser = utils_subparsers.add_parser('load-document', help='Load document with metadata')
    doc_parser.add_argument('--content-path', required=True, help='Content file path')
    doc_parser.add_argument('--metadata-path', help='Metadata file path')
    
    # Config subcommand
    config_parser = subparsers.add_parser('config', help='Configuration management')
    config_subparsers = config_parser.add_subparsers(dest='config_command', help='Config commands')
    
    # Config: create
    create_parser = config_subparsers.add_parser('create', help='Create configuration file')
    create_parser.add_argument('--name', required=True, help='Project name')
    create_parser.add_argument('--base-folder', default='.', help='Base folder')
    create_parser.add_argument('--number-of-prompts', type=int, default=1, help='Number of prompts')
    create_parser.add_argument('--output', required=True, help='Output configuration file')
    
    # Config: validate
    validate_parser = config_subparsers.add_parser('validate', help='Validate configuration')
    validate_parser.add_argument('config_file', help='Configuration file to validate')
    
    # Config: show
    show_parser = config_subparsers.add_parser('show', help='Show configuration details')
    show_parser.add_argument('config_file', help='Configuration file to show')
    
    return parser


def main() -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Configure logging based on arguments
    if args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Handle commands
    if args.command == 'init':
        return cmd_init(args)
    elif args.command == 'process-docs':
        return cmd_process_docs(args)
    elif args.command == 'utils':
        return cmd_utils(args)
    elif args.command == 'config':
        return cmd_config(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
