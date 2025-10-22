# Rally Data Analyzer

A CLI tool to analyze Rally benchmark datasets. Currently supports detecting which datasets contain `_RALLYTS` timestamp markers, with more analysis types planned for future releases.

## Installation

```bash
git clone https://github.com/weltenwort/rally-data-analyzer.git
cd rally-data-analyzer
uv sync
```

## Usage

Analyze one or more dataset directories:

```bash
# Single dataset
uv run rally-data-analyzer /path/to/dataset

# Multiple datasets
uv run rally-data-analyzer /path/to/dataset1 /path/to/dataset2

# Using shell glob patterns
uv run rally-data-analyzer /path/to/datasets/*
```

## Example Output

```
Rally Dataset Analysis
==================================================

Dataset: apache-access-logs
  Status: ✓ Contains _RALLYTS markers

Dataset: nginx-error-logs
  Status: ✗ No _RALLYTS markers found

Summary: 1/2 datasets contain _RALLYTS markers
```

## What It Does

Currently, the tool performs **`_RALLYTS` marker detection**: it looks for `document-N.json` files in each dataset directory and scans them for `_RALLYTS` marker strings.

Additional analysis types may be added in future releases.

## Development

Run tests:

```bash
uv run pytest src/rally_data_analyzer/ -v
```
