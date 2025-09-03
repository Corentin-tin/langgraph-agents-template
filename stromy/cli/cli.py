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

# Import CLI subcommands
from .visualize_schema import cmd_visualize_schema, add_visualize_schema_parser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

def cmd_init(args) -> int:
    """Handle the init subcommand."""
    try:
        # Validate arguments
        if not args.config and not args.name:
            logger.error("Either --name or --config must be provided")
            return 1
        
        if args.config:
            # Load configuration from file
            config = load_config_from_file(args.config)
            logger.info(f"Loaded configuration from {args.config}")
            
            # Override config values with command line arguments if provided
            if args.name:
                config.project_name = args.name
            if args.base_folder != '.':
                config.base_folder = args.base_folder
            if args.prompts:
                config.prompts = args.prompts
            if args.config_template:
                config.config = args.config_template
        else:
            # Create configuration from command line arguments
            config = ProjectConfig(
                project_name=args.name,
                base_folder=args.base_folder,
                prompts=args.prompts if args.prompts else ["prompt_1", "prompt_2", "prompt_3"],
                config=args.config_template if args.config_template else "config"
            )
        
        # Validate configuration
        if args.validate or not args.skip_validation:
            config.validate_base_folder()
            config.validate_templates()
            logger.info("Configuration validation passed")
        
        # Create project structure
        if not args.dry_run:
            create_project_structure(config)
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
        # Create document processing configuration from command line arguments
        doc_config = DocumentProcessorConfig(
            input_folder=args.input,
            output_folder=args.output,
            do_ocr=args.ocr,
            recursive=args.recursive,
            do_splits=False,
            do_chunks=False,
            do_documents=False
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
                do_splits=False,
                do_chunks=False,
                do_documents=False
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




def cmd_serve(args) -> int:
    """Handle the serve subcommand."""
    try:
        # Check if chainlit is available
        try:
            import chainlit as cl
        except ImportError:
            logger.error("Chainlit not installed. Install with: pip install stromy[chainlit]")
            return 1
        
        # Get the path to the Chainlit app
        from pathlib import Path
        app_path = Path(__file__).parent.parent / "chainlit_app" / "app.py"
        
        if not app_path.exists():
            logger.error(f"Chainlit app not found at {app_path}")
            return 1
        
        # Prepare chainlit command
        import subprocess
        import sys
        
        cmd = [
            sys.executable, "-m", "chainlit", "run", str(app_path),
            "--host", args.host,
            "--port", str(args.port)
        ]
        
        if args.watch:
            cmd.append("-w")
        
        if args.debug:
            cmd.append("--debug")
        
        # Set environment variables if provided
        env = None
        if args.env_file:
            import os
            env = os.environ.copy()
            # Load environment file
            if Path(args.env_file).exists():
                with open(args.env_file) as f:
                    for line in f:
                        if '=' in line and not line.strip().startswith('#'):
                            key, value = line.strip().split('=', 1)
                            env[key] = value
        
        logger.info(f"Starting Chainlit server at http://{args.host}:{args.port}")
        logger.info("Press Ctrl+C to stop the server")
        
        # Run the chainlit server
        result = subprocess.run(cmd, env=env)
        return result.returncode
        
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        return 0
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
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
                prompts=args.prompts if args.prompts else ["prompt_1", "prompt_2", "prompt_3"],
                config=args.config_template if args.config_template else "config"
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
            print(f"Prompts: {config.prompts}")
            print(f"Config template: {config.config}")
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
stromy init --name project_name --prompts prompt_1 prompt_2 prompt_3 --config-template issue_analysis --base-folder workspaces/projects

stromy process-docs --input workspaces/projects/project_name/input_raw --output workspaces/projects/project_name/input_loaded --recursive

### Configuration-Driven Workflow

stromy config create --name project_name --base-folder workspaces/projects --prompts prompt_1 prompt_2 prompt_3 prompt_4 --config-template issue_analysis --output workspaces/config/project_name.yaml

stromy config validate workspaces/config/project_name.yaml

stromy init --config workspaces/config/project_name.yaml

stromy process-docs --input workspaces/projects/project_name/input_raw --output workspaces/projects/project_name/input_loaded --recursive"""
    )
    
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose output')
    parser.add_argument('--quiet', '-q', action='store_true', help='Suppress non-error output')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Init subcommand
    init_parser = subparsers.add_parser('init', help='Create project structure')
    init_parser.add_argument('--name', help='Project name (required unless using --config)')
    init_parser.add_argument('--base-folder', default='.', help='Base folder for project (default: .)')
    init_parser.add_argument('--prompts', nargs='+', help='List of prompt folder names (default: prompt_1 prompt_2 prompt_3)')
    init_parser.add_argument('--config-template', help='Config template to use (default: config)')
    init_parser.add_argument('--config', help='Load configuration from YAML file')
    init_parser.add_argument('--save-config', help='Save configuration to YAML file')
    init_parser.add_argument('--dry-run', action='store_true', help='Show what would be created without creating')
    init_parser.add_argument('--skip-validation', action='store_true', help='Skip configuration validation')
    init_parser.add_argument('--validate', action='store_true', help='Only validate configuration, don\'t create')
    
    # Process-docs subcommand
    docs_parser = subparsers.add_parser('process-docs', help='Process documents')
    docs_parser.add_argument('--input', required=True, help='Input folder containing documents')
    docs_parser.add_argument('--output', required=True, help='Output folder for processed documents')
    docs_parser.add_argument('--ocr', action='store_true', help='Enable OCR processing')
    docs_parser.add_argument('--recursive', action='store_true', help='Process subdirectories')
    docs_parser.add_argument('--dry-run', action='store_true', help='Show what would be processed')
    
    
    # Config subcommand
    config_parser = subparsers.add_parser('config', help='Configuration management')
    config_subparsers = config_parser.add_subparsers(dest='config_command', help='Config commands')
    
    # Config: create
    create_parser = config_subparsers.add_parser('create', help='Create configuration file')
    create_parser.add_argument('--name', required=True, help='Project name')
    create_parser.add_argument('--base-folder', default='.', help='Base folder')
    create_parser.add_argument('--prompts', nargs='+', help='List of prompt folder names (default: prompt_1 prompt_2 prompt_3)')
    create_parser.add_argument('--config-template', help='Config template to use (default: config)')
    create_parser.add_argument('--output', required=True, help='Output configuration file')
    
    # Config: validate
    validate_parser = config_subparsers.add_parser('validate', help='Validate configuration')
    validate_parser.add_argument('config_file', help='Configuration file to validate')
    
    # Config: show
    show_parser = config_subparsers.add_parser('show', help='Show configuration details')
    show_parser.add_argument('config_file', help='Configuration file to show')
    
    # Schema visualization subcommand
    add_visualize_schema_parser(subparsers)
    
    # Serve subcommand
    serve_parser = subparsers.add_parser('serve', help='Start Chainlit web interface for agents')
    serve_parser.add_argument('--host', default='0.0.0.0', help='Host to bind to (default: 0.0.0.0)')
    serve_parser.add_argument('--port', type=int, default=8000, help='Port to bind to (default: 8000)')
    serve_parser.add_argument('--watch', '-w', action='store_true', help='Enable auto-reload on code changes')
    serve_parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    serve_parser.add_argument('--env-file', help='Path to environment file to load')
    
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
    elif args.command == 'config':
        return cmd_config(args)
    elif args.command == 'visualize-schema':
        return cmd_visualize_schema(args)
    elif args.command == 'serve':
        return cmd_serve(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
