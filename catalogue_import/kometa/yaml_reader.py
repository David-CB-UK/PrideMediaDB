"""
* Created with assistance from ChatGPT (OpenAI GPT-6).
"""

from pathlib import Path
from ruamel.yaml import YAML

def load_yaml(file_path):
    """
    Load a YAML file and return its contents as Python data.

    Args:
        file_path: Path to the YAML source file.

    Returns:
        The parsed YAML contents as comment-aware
        mappings and sequences.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        YAMLError: If the YAML content is invalid.
        ValueError: If the YAML file is empty.
    """

    # Convert the supplied path into a Path object.
    file_path = Path(file_path)

    # Open the YAML file using UTF-8 text encoding.
    with file_path.open("r", encoding="utf-8") as yaml_file:

        # Safely parse the YAML into Python data.
        yaml = YAML(typ="rt")  # Create a round-trip YAML parser to preserve comments and formatting.
        yaml.allow_duplicate_keys = False  # Reject duplicate mapping keys to prevent ambiguous YAML data.
        data = yaml.load(yaml_file)   # Parse the YAML file while retaining its comment information.

        # An empty YAML file produces None.
        # Reject it because the importer needs actual source data.
        if data is None:
            raise ValueError("The YAML file is empty.")

        # Return the parsed data for further processing.
        return data
