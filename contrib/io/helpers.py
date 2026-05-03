"""Shared I/O helpers reused across Aurora subpackages."""

import json
from typing import Any


def write_json(data: Any, filepath: str, indent: int = 2) -> None:
    """Writes a JSON-serializable object to a file with stringified fallback.

    Args:
        data: JSON-serializable object.
        filepath: Path to the destination JSON file.
        indent: Indentation level for the formatted output.

    """
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=indent, default=str)


def read_json(filepath: str) -> Any:
    """Reads and decodes a JSON file.

    Args:
        filepath: Path to the JSON file.

    Returns:
        Decoded Python object.

    """
    with open(filepath) as f:
        return json.load(f)
