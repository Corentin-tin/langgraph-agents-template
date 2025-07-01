import argparse
import os
import logging

from u_loader.DocumentProcessor import DocumentProcessor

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
        input_folder: The folder containing input documents.
        output_folder: The folder where processed documents will be saved.
        do_ocr: Whether to perform OCR on the documents.
        recursive: Whether to process documents in subdirectories recursively.
        do_splits: Whether to split the documents.
        do_chunks: Whether to chunk the documents.
        do_documents: Whether to create document objects.
    """
    try:
        
        # Create the DocumentProcessor
        _ = DocumentProcessor(
            input_folder=input_folder,
            output_folder=output_folder,
            do_ocr=do_ocr,
            recursive=recursive,
            do_splits=do_splits,
            do_chunks=do_chunks,
            do_documents=do_documents
        )
        
        logger.info(f"Successfully processed documents from {input_folder} to {output_folder}")
    except Exception as e:
        logger.error(f"Error processing documents: {e}")
        raise

def main() -> None:
    """Main function to run when the script is executed directly."""
    input_folder = "input"
    output_folder = "output"
    preload_docs(input_folder, output_folder)

if __name__ == "__main__":
    main()
