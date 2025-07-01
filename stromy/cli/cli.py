import argparse
from pathlib import Path

from ..init.init_folder_tree import init
from ..init.preload_docs import preload_docs

def init_folder_tree():
    parser = argparse.ArgumentParser(description="Init CLI")
    parser.add_argument("--name", help="The folder to create the iterator", required=True)
    parser.add_argument("--number_of_prompts", help="The number of prompts to create", type=int, default=1)
    args = parser.parse_args()
    
    # Set the base folder as the current working directory
    base_folder = "."

    init(
        base_folder=base_folder,
        tree_name=args.name,
        number_of_prompts=args.number_of_prompts
    )

def preload_documents():
    parser = argparse.ArgumentParser(description="Preload documents CLI")
    parser.add_argument("--input", help="Input folder containing documents to process", required=True)
    parser.add_argument("--output", help="Output folder where processed documents will be saved", required=True)
    parser.add_argument("--ocr", help="Perform OCR on the documents", action="store_true")
    parser.add_argument("--recursive", help="Process documents in subdirectories recursively", action="store_true")
    args = parser.parse_args()
    
    preload_docs(
        input_folder=args.input,
        output_folder=args.output,
        do_ocr=args.ocr,
        recursive=args.recursive
    )
    
if __name__ == "__main__":
    init_folder_tree()
