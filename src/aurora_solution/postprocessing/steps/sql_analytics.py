import logging
import os
import sqlite3

import pandas as pd

from aurora_solution.postprocessing.sql_queries import DDL, ANALYTICAL_QUERIES
from .const import OutputFile


def _execute_query(conn: sqlite3.Connection, name: str, sql: str, dst_dirpath: str) -> None:
    """Executes a single analytical query and saves its result as CSV.

    Args:
        conn: Open SQLite connection.
        name: Query identifier used for the output filename.
        sql: SQL statement to execute.
        dst_dirpath: Destination directory for the CSV file.

    """
    try:
        df = pd.read_sql(sql, conn)
        filename = f'sql_{name}.csv'
        dst_filepath = os.path.join(dst_dirpath, filename)
        df.to_csv(dst_filepath, index=False)
        logging.info(f'SQL `{name}`: {len(df)} rows -> `{filename}`.')
    except Exception as exc:
        logging.error(f'SQL `{name}` failed: {exc}')


def save_ddl(dst_dirpath: str) -> None:
    """Writes the DDL and analytical queries to files in `dst_dirpath`.

    Args:
        dst_dirpath: Destination directory.

    """
    ddl_filepath = os.path.join(dst_dirpath, OutputFile.DDL)
    with open(ddl_filepath, 'w') as f:
        f.write(DDL)
    logging.info(f'DDL saved -> `{OutputFile.DDL}`.')

    queries_filepath = os.path.join(dst_dirpath, OutputFile.QUERIES)
    content = '\n\n'.join(f'-- {name}\n{sql}' for name, sql in ANALYTICAL_QUERIES.items())
    with open(queries_filepath, 'w') as f:
        f.write(content)


def execute_analytical_queries(conn: sqlite3.Connection, dst_dirpath: str) -> None:
    """Executes every analytical query and saves results as CSV files.

    Args:
        conn: Open SQLite connection.
        dst_dirpath: Destination directory for the CSV files.

    """
    for name, sql in ANALYTICAL_QUERIES.items():
        _execute_query(conn, name, sql, dst_dirpath)
