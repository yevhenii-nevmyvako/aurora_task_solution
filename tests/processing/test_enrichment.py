"""Unit tests for `aurora_solution.processing.steps.enrichment`."""

import pandas as pd

from aurora_solution.const import CustomerColumn, ProductColumn
from aurora_solution.processing.steps.enrichment import build_enriched_dataset


class TestBuildEnrichedDataset:

    def test_joins_all_four_tables(self, datasets: dict):
        """Joins invoice items with purchases, products, and customers."""
        result = build_enriched_dataset(datasets)
        assert CustomerColumn.TYPE in result.columns
        assert ProductColumn.CATEGORY in result.columns

    def test_row_count_matches_invoice_items(self, datasets: dict):
        """Resulting row count equals the invoice items source after inner join."""
        result = build_enriched_dataset(datasets)
        assert len(result) == len(datasets['invoice_items'])

    def test_keeps_line_total(self, datasets: dict):
        """Preserves the `line_total` column from invoice items."""
        result = build_enriched_dataset(datasets)
        assert 'line_total' in result.columns
