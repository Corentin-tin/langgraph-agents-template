import logging
from pathlib import Path
from typing import Optional

# Note: This module has a dependency on 'u_loader.DocumentProcessor'
# which is not part of the stromy package. This should be made optional
# or moved to a separate extension module.

try:
    from u_loader.DocumentProcessor import DocumentProcessor
    HAS_U_LOADER = True
except ImportError:
    HAS_U_LOADER = False
    DocumentProcessor = None

# Initialize logger
logger = logging.getLogger(__name__)

def preload_docs(
    input_folder: str,
    output_folder: str,
    do_ocr: bool = False,
    recursive: bool = False,
    do_splits: bool = False,
    do_chunks: bool = False,
    do_documents: bool = False
) -> None:
    """
    Preload documents from input folder to output folder using DocumentProcessor.
    
    Args:
        input_folder (str): The folder containing input documents.
        output_folder (str): The folder where processed documents will be saved.
        do_ocr (bool): Whether to perform OCR on the documents.
        recursive (bool): Whether to process documents in subdirectories recursively.
        do_splits (bool): Whether to split the documents.
        do_chunks (bool): Whether to chunk the documents.
        do_documents (bool): Whether to create document objects.
    
    Raises:
        ImportError: If u_loader.DocumentProcessor is not available.
        ValueError: If input_folder doesn't exist or is invalid.
        OSError: If there are issues with file operations.
    """
    # Check if u_loader is available
    if not HAS_U_LOADER:
        raise ImportError(
            "u_loader.DocumentProcessor is not available. "
            "Please install the u_loader package or use an alternative document processor."
        )
    
    # Input validation
    if not input_folder or not output_folder:
        raise ValueError("input_folder and output_folder cannot be empty")
    
    input_path = Path(input_folder)
    output_path = Path(output_folder)
    
    if not input_path.exists():
        raise ValueError(f"Input folder does not exist: {input_folder}")
    
    if not input_path.is_dir():
        raise ValueError(f"Input path is not a directory: {input_folder}")
    
    try:
        # Create output directory if it doesn't exist
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Create the DocumentProcessor
        processor = DocumentProcessor(
            input_folder=input_folder,
            output_folder=output_folder,
            do_ocr=do_ocr,
            recursive=recursive,
            do_splits=do_splits,
            do_chunks=do_chunks,
            do_documents=do_documents
        )
        
        logger.info(f"Successfully processed documents from {input_folder} to {output_folder}")
        return processor
        
    except Exception as e:
        logger.error(f"Error processing documents: {e}")
        raise

def main() -> None:
    """Main function to run when the script is executed directly."""
    input_folder = "input"
    output_folder = "output"
    
    try:
        preload_docs(input_folder, output_folder)
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        print("Error: u_loader package is required but not installed.")
        print("Install it with: pip install u_loader")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise

if __name__ == "__main__":
    main()
