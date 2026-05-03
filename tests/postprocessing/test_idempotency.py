"""Unit tests for `aurora_solution.postprocessing.steps.idempotency`."""

import json
import os

import pytest

from aurora_solution.postprocessing.steps.const import OutputFile
from aurora_solution.postprocessing.steps.idempotency import (
    compute_manifest, save_manifest, check_should_skip,
)


@pytest.fixture
def src_dirpath(tmp_path):
    """Creates two CSV files inside a temporary directory and returns its path."""
    (tmp_path / 'customers_x.csv').write_text('id,name\n1,a\n')
    (tmp_path / 'products_y.csv').write_text('id,price\n10,1.0\n')
    return str(tmp_path)


class TestComputeManifest:

    def test_includes_all_csv_files(self, src_dirpath):
        """Manifest contains an entry for every CSV in the source directory."""
        manifest = compute_manifest(src_dirpath)
        assert set(manifest.keys()) == {'customers_x.csv', 'products_y.csv'}

    def test_hash_is_stable_for_same_content(self, src_dirpath):
        """Two consecutive computations on unchanged files yield equal hashes."""
        first = compute_manifest(src_dirpath)
        second = compute_manifest(src_dirpath)
        assert first == second

    def test_hash_changes_when_content_changes(self, src_dirpath):
        """Modifying file content changes its hash in the manifest."""
        first = compute_manifest(src_dirpath)
        with open(os.path.join(src_dirpath, 'customers_x.csv'), 'a') as f:
            f.write('2,b\n')
        second = compute_manifest(src_dirpath)
        assert first['customers_x.csv'] != second['customers_x.csv']


class TestCheckShouldSkip:

    def test_returns_false_if_no_manifest(self, src_dirpath, tmp_path):
        """Returns False when no previous manifest exists."""
        dst_dirpath = tmp_path / 'out'
        dst_dirpath.mkdir()
        assert check_should_skip(str(dst_dirpath), src_dirpath) is False

    def test_returns_true_if_inputs_unchanged(self, src_dirpath, tmp_path):
        """Returns True when the previous manifest matches current inputs."""
        dst_dirpath = tmp_path / 'out'
        dst_dirpath.mkdir()
        save_manifest(str(dst_dirpath), src_dirpath)
        assert check_should_skip(str(dst_dirpath), src_dirpath) is True

    def test_returns_false_if_inputs_changed(self, src_dirpath, tmp_path):
        """Returns False when input files were modified after the previous manifest."""
        dst_dirpath = tmp_path / 'out'
        dst_dirpath.mkdir()
        save_manifest(str(dst_dirpath), src_dirpath)
        with open(os.path.join(src_dirpath, 'customers_x.csv'), 'a') as f:
            f.write('2,b\n')
        assert check_should_skip(str(dst_dirpath), src_dirpath) is False

    def test_returns_false_if_manifest_corrupted(self, src_dirpath, tmp_path):
        """Returns False when the manifest file is unreadable JSON."""
        dst_dirpath = tmp_path / 'out'
        dst_dirpath.mkdir()
        manifest_filepath = dst_dirpath / OutputFile.MANIFEST
        manifest_filepath.write_text('not a json')
        assert check_should_skip(str(dst_dirpath), src_dirpath) is False


class TestSaveManifest:

    def test_writes_valid_json(self, src_dirpath, tmp_path):
        """Writes a valid JSON manifest containing every source CSV name."""
        dst_dirpath = tmp_path / 'out'
        dst_dirpath.mkdir()
        save_manifest(str(dst_dirpath), src_dirpath)

        manifest_filepath = dst_dirpath / OutputFile.MANIFEST
        assert manifest_filepath.exists()

        with open(manifest_filepath) as f:
            content = json.load(f)
        assert 'customers_x.csv' in content
        assert 'products_y.csv' in content
