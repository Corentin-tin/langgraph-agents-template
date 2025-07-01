# Stromy CLI

Stromy provides two command-line interfaces (CLIs) for managing different aspects of your project:

1. `stromy-init`: For initializing a new folder structure for your project
2. `stromy-preload`: For preloading and processing documents

## stromy-init

This command creates a standardized folder structure for your project, including input/output folders and prompt templates.

### Usage

```bash
stromy-init --name PROJECT_NAME [--number_of_prompts N]
```

### Arguments

| Argument | Description | Required | Default |
|----------|-------------|----------|---------|
| `--name` | The name of the folder to create for your project | Yes | N/A |
| `--number_of_prompts` | The number of prompt folders to create (a_prompt, b_prompt, etc.) | No | 1 |

### Example

```bash
# Create a project named "my_project" with default settings (1 prompt)
stromy-init --name my_project

# Create a project named "complex_project" with 3 prompts
stromy-init --name complex_project --number_of_prompts 3
```

### Output Structure

```
project_name/
├── input_raw/
├── input_loaded/
├── intermediate_output/
├── db/
├── output/
├── prompts/
│   ├── a_prompt/
│   │   ├── content/
│   │   │   ├── system.txt
│   │   │   └── human.txt
│   │   ├── context/
│   │   │   ├── system.txt
│   │   │   └── human.txt
│   │   └── Schema.py
│   ├── b_prompt/
│   │   └── ...
│   └── ...
└── settings.yaml
```

## stromy-preload

This command processes documents from an input folder and saves the processed versions to an output folder using the DocumentProcessor.

### Usage

```bash
stromy-preload --input INPUT_FOLDER --output OUTPUT_FOLDER [--ocr] [--recursive]
```

### Arguments

| Argument | Description | Required | Default |
|----------|-------------|----------|---------|
| `--input` | Input folder containing documents to process | Yes | N/A |
| `--output` | Output folder where processed documents will be saved | Yes | N/A |
| `--ocr` | Perform OCR on the documents | No | False |
| `--recursive` | Process documents in subdirectories recursively | No | False |

### Example

```bash
# Process documents from the "raw_docs" folder into the "processed_docs" folder
stromy-preload --input projects/my_project/input_raw --output projects/my_project/input_loaded

# Process documents with OCR and recursive directory scanning
stromy-preload --input projects/my_project/input_raw --output projects/my_project/input_loaded --ocr --recursive
```