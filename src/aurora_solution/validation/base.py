from typing import Dict, Optional

import pandas as pd

from .steps.base import apply_critical, apply_quality


def apply_validation(
        datasets: Dict[str, pd.DataFrame],
        date_min_year: Optional[int] = None, date_max_year: Optional[int] = None,
) -> dict:
    """Runs critical validation followed by the quality report.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.
        date_min_year: Override for the suit-level `date_min_year` bound.
        date_max_year: Override for the suit-level `date_max_year` bound.

    Raises:
        ValidationError: If any critical check fails.

    Returns:
        Quality report as a nested dictionary `{table: {rule: result}}`.

    """
    apply_critical(datasets)
    return apply_quality(datasets, date_min_year=date_min_year, date_max_year=date_max_year)
