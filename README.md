# Aurora Task Solution

A small ETL pipeline that loads four related CSV tables (`customers`, `products`,
`purchases`, `invoice_items`), validates and cleans them, computes a set of
analytical aggregations and persists the results both as CSV files and as a
local SQLite star-schema database (`dim_customers`, `dim_products`,
`fact_sales`).

## Pipeline Overview

The pipeline is split into four phases, each implemented under
`src/aurora_solution/<phase>/`:

1. **Preprocessing** — load CSVs (full and chunked), cast types, drop
   duplicates, normalise text, parse dates, recompute `line_total`.
2. **Validation** — critical structural checks (raises `ValidationError`
   aggregating every issue) and a soft quality report (NULLs, duplicates,
   positive values, IQR outliers, referential integrity, date range).
3. **Processing** — build a single enriched dataset by joining the four tables
   and compute seven analytical aggregations: top customers, top products,
   monthly revenue, category share, cumulative revenue, customer-type
   comparison, quarterly trend.
4. **Postprocessing** — save the quality report (`quality_report.json`), every
   analytical DataFrame as `analytics_*.csv`, generate DDL (`ddl.sql`,
   `queries.sql`), load the SQLite database (`aurora.db`), execute analytical
   SQL queries (top-N by category, retention, anti-join) saving each as
   `sql_*.csv`, and write a hash manifest (`manifest.json`) used for
   idempotency: a second run with unchanged inputs is skipped early.

The orchestrator (`aurora_solution.base.run_pipeline`) chains all four phases.
Each phase is also runnable in isolation through its own CLI command.

## Project Layout

```
aurora_task_solution/
|-- contrib/                  Reusable helpers
|   |-- cli/helpers.py        Top-level CLI error handler + exit codes
|   `-- io/helpers.py         JSON read/write helpers
|-- data/                     Input CSV files
|-- scripts/                  CLI entry points (Click)
|   |-- aurora.py             Group: aurora <subcommand>
|   |-- etl_pipeline.py       Full pipeline
|   |-- data_quality_checks.py  Validation only
|   `-- sql_analytics.py      DDL + analytical SQL queries
|-- src/aurora_solution/          Library code
|   |-- base.py               run_pipeline orchestrator
|   |-- preprocessing/        Load + clean
|   |-- validation/           Critical + quality
|   |-- processing/           Enrichment + aggregations
|   `-- postprocessing/       Quality JSON, CSV exports, SQL artifacts, manifest
|-- tests/                    Pytest unit tests (~70 tests)
|-- Dockerfile
|-- requirements.txt
`-- setup.py
```

## Installation

### Clone via SSH

```bash
git clone git@github.com:<owner>/<repo>.git
cd <repo>/aurora_task_solution
```

### Install with venv

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

After installation the following console scripts are available on `PATH`:

- `aurora` — Click group with three subcommands (`etl_pipeline`,
  `data_quality_checks`, `sql_analytics`).
- `aurora_etl_pipeline` — full pipeline as a standalone command.
- `aurora_data_quality_checks` — validation only.
- `aurora_sql_analytics` — DDL + SQL analytics only.

Run the test suite:

```bash
pytest
```

### Install with Docker

```bash
docker build -t aurora-task .
```

The image installs the package in editable mode and uses `aurora` as its
`ENTRYPOINT`. Mount a host directory for the output so the artifacts persist
after the container exits:

```bash
docker run --rm -v $(pwd)/output:/aurora_task_solution/output aurora-task etl_pipeline
```

To use external input data instead of the bundled files, mount it too:

```bash
docker run --rm \
    -v $(pwd)/my_data:/aurora_task_solution/data \
    -v $(pwd)/output:/aurora_task_solution/output \
    aurora-task etl_pipeline -src /aurora_task_solution/data -dst /aurora_task_solution/output
```

## CLI Commands

All commands accept `-src/--src_dirpath` (input CSV directory, default `data`)
and, where applicable, `-dst/--dst_dirpath` (output directory, default
`output`). Add `-v/--verbose` before the subcommand for DEBUG-level logging
(`aurora -v <subcommand> ...`).

| Command | Purpose |
|---|---|
| `aurora etl_pipeline` | Run the full ETL pipeline (preprocessing -> validation -> processing -> postprocessing). |
| `aurora data_quality_checks` | Run preprocessing + validation only and print the quality report as JSON to stdout. |
| `aurora sql_analytics` | Run preprocessing, build the SQLite star schema and execute analytical SQL queries (top-N by category, retention, anti-join). |

Each subcommand is also exposed as a standalone executable
(`aurora_etl_pipeline`, `aurora_data_quality_checks`, `aurora_sql_analytics`)
with the same options.

### Common Options

- `-src, --src_dirpath` directory containing the four input CSV files
  (`customers_*.csv`, `products_*.csv`, `purchases_*.csv`,
  `invoice_items_*.csv`).
- `-dst, --dst_dirpath` directory where every artifact is written.
- `-c, --chunk_mb` (etl_pipeline) target chunk size in MB for the chunked CSV
  loader. Auto-detected from file size when omitted.
- `--date_min_year`, `--date_max_year` (etl_pipeline, data_quality_checks)
  override the per-suit year range used in the date-validation check.

### Exit Codes

The CLI wraps every command with a top-level error handler that returns
deterministic exit codes:

- `0` success.
- `1` unexpected error (full traceback logged).
- `2` validation error (`ValidationError` aggregating every issue).
- `3` file not found.
- `4` invalid input value (`ValueError`, `KeyError`).

## Examples (using the bundled `data/` files)

The repository ships with four sample CSVs in `data/`:
`customers_*`, `products_*`, `purchases_*`, `invoice_items_*` (UUID suffixes
identify a single dataset version).

### Full pipeline

```bash
aurora etl_pipeline -src data -dst output
```

What it does:

1. Reads all four CSVs.
2. Demonstrates chunked loading on the largest table (`purchases`).
3. Cleans every table (deduplication, type casting, date parsing,
   non-positive filter, line-total recomputation).
4. Runs critical validation across all tables; collects every error and
   raises a single `ValidationError` if any check fails.
5. Builds the quality report (NULLs, duplicates, positives, IQR outliers,
   referential integrity, date range).
6. Joins the four tables into an enriched dataset and computes seven
   aggregations.
7. Persists outputs to `output/`.

Generated files in `output/`:

- `quality_report.json` per-table, per-rule report.
- `analytics_top_customers.csv`, `analytics_top_products.csv`,
  `analytics_monthly_revenue.csv`, `analytics_category_share.csv`,
  `analytics_cumulative_revenue.csv`,
  `analytics_customer_type_comparison.csv`,
  `analytics_quarterly_trend.csv`.
- `ddl.sql`, `queries.sql` star-schema definition and analytical queries.
- `aurora.db` SQLite database (`dim_customers`, `dim_products`,
  `fact_sales`).
- `sql_top_n_by_category.csv`, `sql_retention.csv`, `sql_anti_join.csv`
  analytical SQL query results.
- `manifest.json` MD5 hashes of input CSVs (used for idempotency on the
  next run).

A second run with unchanged inputs:

```bash
aurora etl_pipeline -src data -dst output
```

skips the work entirely (`Idempotency: inputs unchanged, skipping pipeline.`).

### Override date range used in validation

```bash
aurora etl_pipeline -src data -dst output --date_min_year 2023 --date_max_year 2024
```

The `purchases.date_range` quality check then uses the supplied bounds
instead of the per-suit defaults.

### Force chunked loading

```bash
aurora etl_pipeline -src data -dst output -c 5
```

Forces the chunked CSV loader to use ~5 MB chunks; per-chunk progress is
logged at DEBUG level (visible with `-v`).

### Quality checks only

```bash
aurora data_quality_checks -src data
```

What it does:

1. Loads and cleans all four tables.
2. Runs critical validation. If any check fails, exits with code `2` and
   logs every aggregated error.
3. Prints the quality report as JSON to stdout.

Pipe to a file:

```bash
aurora data_quality_checks -src data > quality.json
```

### SQL analytics only

```bash
aurora sql_analytics -src data -dst output
```

What it does:

1. Loads and cleans all four tables.
2. Writes `ddl.sql` and `queries.sql` to `output/`.
3. Creates `output/aurora.db` and loads `dim_customers`, `dim_products`,
   `fact_sales`.
4. Executes the three analytical queries and saves each result as
   `output/sql_<query_name>.csv`.

### Verbose logging

Add `-v` to the group command to enable DEBUG-level logging across the run:

```bash
aurora -v etl_pipeline -src data -dst output
```

Per-chunk loader progress and other DEBUG messages become visible.
