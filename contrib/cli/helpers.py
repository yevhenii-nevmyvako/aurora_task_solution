"""CLI helpers: structured top-level error handling and exit codes."""

import logging
import sys
from functools import wraps
from typing import Callable

from aurora_solution.validation import ValidationError


class ExitCode:
    SUCCESS = 0
    UNEXPECTED_ERROR = 1
    VALIDATION_ERROR = 2
    FILE_NOT_FOUND = 3
    INVALID_INPUT = 4


def cli_error_handler(func: Callable) -> Callable:
    """Wraps a CLI function to convert exceptions into structured exit codes.

    Logs each error with the appropriate level and exits with a deterministic code:\n
        - 0: success.\n
        - 1: unexpected error (logged with traceback).\n
        - 2: validation error.\n
        - 3: file not found.\n
        - 4: invalid input value.\n

    Args:
        func: CLI function to wrap.

    Returns:
        Wrapped function that exits the process on error.

    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValidationError as exc:
            logging.error(f'Validation failed:\n{exc}')
            sys.exit(ExitCode.VALIDATION_ERROR)
        except FileNotFoundError as exc:
            logging.error(f'File not found: {exc}')
            sys.exit(ExitCode.FILE_NOT_FOUND)
        except (ValueError, KeyError) as exc:
            logging.error(f'Invalid input: {exc}')
            sys.exit(ExitCode.INVALID_INPUT)
        except Exception as exc:
            logging.error(f'Unexpected error: {exc}', exc_info=True)
            sys.exit(ExitCode.UNEXPECTED_ERROR)

    return wrapper
