import glob
import hashlib
import json
import logging
import os

from contrib.io.helpers import read_json, write_json
from .const import OutputFile


def _compute_file_hash(filepath: str) -> str:
    """Computes the MD5 hash of a file by streaming 8 KiB chunks.

    Args:
        filepath: Path to the file.

    Returns:
        Hex-encoded MD5 hash.

    """
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def compute_manifest(src_dirpath: str) -> dict:
    """Computes a manifest mapping each CSV file name to its content hash.

    Args:
        src_dirpath: Directory containing source CSV files.

    Returns:
        Dictionary `{filename: md5_hash}`.

    """
    csv_filepaths = sorted(glob.glob(os.path.join(src_dirpath, '*.csv')))
    return {os.path.basename(filepath): _compute_file_hash(filepath) for filepath in csv_filepaths}


def check_should_skip(dst_dirpath: str, src_dirpath: str) -> bool:
    """Checks whether the pipeline can be skipped because inputs are unchanged.

    Args:
        dst_dirpath: Directory where the previous manifest is stored.
        src_dirpath: Directory containing the current source CSV files.

    Returns:
        True if the previous manifest matches the current inputs, False otherwise.

    """
    manifest_filepath = os.path.join(dst_dirpath, OutputFile.MANIFEST)
    if not os.path.exists(manifest_filepath):
        return False

    current = compute_manifest(src_dirpath)
    try:
        previous = read_json(manifest_filepath)
    except (json.JSONDecodeError, OSError):
        return False

    if current == previous:
        logging.info('Idempotency: inputs unchanged, skipping pipeline.')
        return True
    return False


def save_manifest(dst_dirpath: str, src_dirpath: str) -> None:
    """Saves the manifest of input file hashes for future idempotency checks.

    Args:
        dst_dirpath: Destination directory for the manifest file.
        src_dirpath: Directory containing source CSV files.

    """
    manifest = compute_manifest(src_dirpath)
    manifest_filepath = os.path.join(dst_dirpath, OutputFile.MANIFEST)
    write_json(manifest, manifest_filepath)
    logging.info(f'Manifest saved -> `{OutputFile.MANIFEST}`.')
