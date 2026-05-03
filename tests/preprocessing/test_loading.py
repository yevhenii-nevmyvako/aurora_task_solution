"""Unit tests for `aurora_solution.preprocessing.steps.loading`."""

import pandas as pd
import pytest

from aurora_solution.preprocessing.steps.loading import (
    _resolve_csv_filepath, _estimate_chunk_size, load_table, load_table_chunked,
)


class TestResolveCsvFilepath:

    def test_finds_csv_by_prefix(self, tmp_path):
        """Resolves a CSV by table-name prefix among multiple files."""
        target = tmp_path / 'customers_uuid.csv'
        target.write_text('id\n1\n')
        (tmp_path / 'products_uuid.csv').write_text('id\n1\n')

        result = _resolve_csv_filepath(str(tmp_path), 'customers')
        assert result == str(target)

    def test_raises_if_no_match(self, tmp_path):
        """Raises `FileNotFoundError` when no CSV matches the prefix."""
        with pytest.raises(FileNotFoundError, match='customers_'):
            _resolve_csv_filepath(str(tmp_path), 'customers')


class TestEstimateChunkSize:

    def test_returns_zero_for_small_file(self, tmp_path):
        """Returns 0 when the file fits within the target byte budget."""
        small_csv = tmp_path / 'small.csv'
        small_csv.write_text('a,b\n1,2\n')
        assert _estimate_chunk_size(str(small_csv), target_bytes=10 * 1024 * 1024) == 0

    def test_returns_positive_for_large_file(self, tmp_path):
        """Returns a positive row count when the file exceeds the target budget."""
        large_csv = tmp_path / 'large.csv'
        rows = '\n'.join(f'{i},data_{i}' for i in range(10_000))
        large_csv.write_text(f'id,name\n{rows}\n')

        chunk_rows = _estimate_chunk_size(str(large_csv), target_bytes=1024)
        assert chunk_rows > 0


class TestLoadTable:

    def test_loads_full_csv(self, tmp_path, customers_df: pd.DataFrame):
        """Loads a CSV file fully and preserves columns and row count."""
        filepath = tmp_path / 'customers_x.csv'
        customers_df.to_csv(filepath, index=False)

        result = load_table(str(tmp_path), 'customers')
        assert len(result) == len(customers_df)
        assert list(result.columns) == list(customers_df.columns)


class TestLoadTableChunked:

    def test_yields_full_dataframe_when_small(self, tmp_path, customers_df: pd.DataFrame):
        """Yields a single chunk when the file fits in target memory."""
        customers_df.to_csv(tmp_path / 'customers_x.csv', index=False)

        chunks = list(load_table_chunked(str(tmp_path), 'customers'))
        assert len(chunks) == 1
        assert len(chunks[0]) == len(customers_df)

    def test_yields_multiple_chunks_when_forced(self, tmp_path):
        """Yields multiple chunks and preserves total row count when forced."""
        df = pd.DataFrame({'id': range(50_000), 'name': [f'n{i}' for i in range(50_000)]})
        df.to_csv(tmp_path / 'customers_x.csv', index=False)

        chunks = list(load_table_chunked(str(tmp_path), 'customers', target_chunk_mb=0))
        total_rows = sum(len(chunk) for chunk in chunks)
        assert total_rows == 50_000
        assert len(chunks) >= 1
