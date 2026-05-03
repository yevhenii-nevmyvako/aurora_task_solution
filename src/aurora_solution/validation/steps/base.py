import logging
from typing import Dict, List, Optional

import pandas as pd

from .suit import ALL_SUITS
from .critical_checks import validate_table
from .quality_report import collect_report


class ValidationError(Exception):
    """Aggregates multiple validation error messages into a single exception."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f'{len(errors)} validation error(s):\n' + '\n'.join(errors))


def apply_critical(datasets: Dict[str, pd.DataFrame]) -> None:
    """Runs critical structural checks across all tables and raises on any error.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.

    Raises:
        ValidationError: If any critical check fails. The exception aggregates all errors.

    """
    errors: List[str] = []

    for suit in ALL_SUITS:
        validate_table(suit, datasets[suit.table], errors)

    if errors:
        for err in errors:
            logging.error(f'Critical validation error: {err}')
        raise ValidationError(errors)

    logging.info('Critical validation passed.')


def apply_quality(
        datasets: Dict[str, pd.DataFrame],
        date_min_year: Optional[int] = None, date_max_year: Optional[int] = None,
) -> dict:
    """Builds the per-table quality report and logs an aggregated pass ratio.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.
        date_min_year: Override for the suit-level `date_min_year` bound.
        date_max_year: Override for the suit-level `date_max_year` bound.

    Returns:
        Nested dictionary `{table: {rule: {'passed': bool, 'details': str}}}`.

    """
    report = {}

    for suit in ALL_SUITS:
        report[suit.table] = collect_report(
            suit, datasets[suit.table], datasets,
            date_min_year=date_min_year, date_max_year=date_max_year,
        )

    passed = sum(1 for table in report.values() for rule in table.values() if rule['passed'])
    total = sum(len(table) for table in report.values())
    logging.info(f'Quality rules: {passed}/{total} passed.')
    return report
