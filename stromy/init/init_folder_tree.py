import os
import logging

# Initialize logger
logger = logging.getLogger(__name__)

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates')

def init(
    base_folder: str,
    tree_name: str,
    number_of_prompts: int = 1
) -> None:
    """
    Create a folder tree with the structure:
        tree_name/
            input_raw/
            input_loaded/
            intermediate_output/
            db/
            output/
            prompts/
                a_prompt/
                    content/
                        system.txt
                        human.txt
                    context/
                        system.txt
                        human.txt
                    Schema.py
                b_prompt/
                    content/
                        system.txt
                        human.txt
                    context/
                        system.txt
                        human.txt
                    Schema.py
                ...
            settings.yaml
    Args:
        base_folder: The base directory where the tree will be created.
        tree_name: The name of the root folder for the tree.
        number_of_prompts: The number of prompt folders to create.
    """
    root_path = os.path.join(base_folder, tree_name)
    subfolders = [
        'input_raw',
        'input_loaded',
        'output',
        'intermediate_output',
        'db',
    ]
    for i in range(number_of_prompts):
        prompt_letter = chr(97 + i)  # 97 is ASCII for 'a'
        subfolders.append(os.path.join('prompts', f'{prompt_letter}_prompt', 'content'))
        subfolders.append(os.path.join('prompts', f'{prompt_letter}_prompt', 'context'))

    files_to_create = [
        ('settings.yaml', os.path.join(TEMPLATES_DIR, 'settings.yaml'))
    ]

    for i in range(number_of_prompts):
        prompt_letter = chr(97 + i)  # 97 is ASCII for 'a'
        template_letter = '1'  # We'll still use the '1_prompt' template for all alphabetic prompts
        
        files_to_create.append((os.path.join('prompts', f'{prompt_letter}_prompt', 'Schema.py'), os.path.join(TEMPLATES_DIR, 'prompts', f'{template_letter}_prompt', 'Schema.py')))
        files_to_create.append((os.path.join('prompts', f'{prompt_letter}_prompt', 'content', 'system.txt'), os.path.join(TEMPLATES_DIR, 'prompts', f'{template_letter}_prompt', 'content', 'system.txt')))
        files_to_create.append((os.path.join('prompts', f'{prompt_letter}_prompt', 'content', 'human.txt'), os.path.join(TEMPLATES_DIR, 'prompts', f'{template_letter}_prompt', 'content', 'human.txt')))
        files_to_create.append((os.path.join('prompts', f'{prompt_letter}_prompt', 'context', 'system.txt'), os.path.join(TEMPLATES_DIR, 'prompts', f'{template_letter}_prompt', 'context', 'system.txt')))
        files_to_create.append((os.path.join('prompts', f'{prompt_letter}_prompt', 'context', 'human.txt'), os.path.join(TEMPLATES_DIR, 'prompts', f'{template_letter}_prompt', 'context', 'human.txt')))

    try:
        os.makedirs(root_path, exist_ok=True)
        logger.info(f"Created root folder: {root_path}")
        for sub in subfolders:
            sub_path = os.path.join(root_path, sub)
            os.makedirs(sub_path, exist_ok=True)
            logger.debug(f"Created subfolder: {sub_path}")
        for rel_path, template_path in files_to_create:
            file_path = os.path.join(root_path, rel_path)
            if not os.path.exists(file_path):
                try:
                    with open(template_path, 'r') as template_file:
                        content = template_file.read()
                    with open(file_path, 'w') as f:
                        f.write(content)
                    logger.debug(f"Created file from template: {file_path}")
                except Exception as e:
                    logger.error(f"Error reading/writing {rel_path} template: {e}")
                    raise
            else:
                logger.debug(f"File already exists: {file_path}")
    except Exception as e:
        logger.error(f"Error creating folder tree: {e}")
        raise

def main() -> None:
    base_folder: str = "."
    tree_name: str = "iterator_test"
    init(base_folder, tree_name)

if __name__ == "__main__":
    main()