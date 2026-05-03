import logging
from typing import Dict, Tuple

import pandas as pd

from .steps.const import AnalyticsKey
from .steps.enrichment import build_enriched_dataset
from .steps.aggregation import (
    compute_top_customers, compute_top_products, compute_monthly_revenue,
    compute_category_share, compute_cumulative_revenue,
    compute_customer_type_comparison, compute_quarterly_trend,
)


def _compute_analytics(enriched: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Runs all aggregation functions against a pre-computed enriched dataset.

    Args:
        enriched: Enriched DataFrame produced by `build_enriched_dataset`.

    Returns:
        Dictionary mapping analytics key (`AnalyticsKey.*`) to the resulting DataFrame.

    """
    return {
        AnalyticsKey.TOP_CUSTOMERS: compute_top_customers(enriched),
        AnalyticsKey.TOP_PRODUCTS: compute_top_products(enriched),
        AnalyticsKey.MONTHLY_REVENUE: compute_monthly_revenue(enriched),
        AnalyticsKey.CATEGORY_SHARE: compute_category_share(enriched),
        AnalyticsKey.CUMULATIVE_REVENUE: compute_cumulative_revenue(enriched),
        AnalyticsKey.CUSTOMER_TYPE_COMPARISON: compute_customer_type_comparison(enriched),
        AnalyticsKey.QUARTERLY_TREND: compute_quarterly_trend(enriched),
    }


def apply_processing(datasets: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Builds the enriched dataset and computes all analytical aggregations.

    Args:
        datasets: Mapping of table name to its cleaned DataFrame.

    Returns:
        Tuple of (enriched DataFrame, analytics dict). The enriched dataset is
        returned so downstream consumers (e.g. SQLite loader) can reuse it
        instead of rebuilding it from raw datasets.

    """
    logging.info('Enriching dataset.')
    enriched = build_enriched_dataset(datasets)

    logging.info('Computing aggregations.')
    analytics = _compute_analytics(enriched)

    return enriched, analytics
