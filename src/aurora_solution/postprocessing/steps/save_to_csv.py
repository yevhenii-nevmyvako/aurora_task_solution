import logging
import os
from typing import Dict

import pandas as pd


def save_analytics_csv(analytics: Dict[str, pd.DataFrame], dst_dirpath: str) -> None:
    """Saves each analytics DataFrame to `analytics_<key>.csv` in `dst_dirpath`.

    Args:
        analytics: Mapping of analytics key to its DataFrame.
        dst_dirpath: Destination directory for CSV files.

    """
    for name, df in analytics.items():
        filename = f'analytics_{name}.csv'
        dst_filepath = os.path.join(dst_dirpath, filename)
        df.to_csv(dst_filepath, index=False)
        logging.info(f'Saved analytics `{name}`: {len(df)} rows -> `{filename}`.')
