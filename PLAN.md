# Rally Data Analyzer - Implementation Plan

## Project Overview

A Python CLI tool to analyze Rally benchmark datasets and detect the presence of `_RALLYTS` timestamp markers in JSON documents using fast scanning of uncompressed files only.

## Architecture & Components

### 1. Project Structure

```
rally-data-analyzer/
├── flake.nix                  # Existing Nix development environment
├── pyproject.toml             # Python project configuration (uv-based)
├── README.md                  # Documentation
└── src/
    └── rally_data_analyzer/
        ├── __init__.py
        ├── __main__.py        # CLI entry point
        ├── cli.py             # Command-line interface (using argparse)
        ├── cli_test.py        # Tests for CLI
        ├── analyzer.py        # Core analysis logic
        ├── analyzer_test.py   # Tests for analyzer
        ├── dataset.py         # Dataset representation and detection
        ├── dataset_test.py    # Tests for dataset
        ├── scanner.py         # File/directory scanning logic
        ├── scanner_test.py    # Tests for scanner
        ├── reporter.py        # Output formatting and reporting
        └── reporter_test.py   # Tests for reporter
```

### 2. Core Functionality Breakdown

#### a. Dataset Scanner (`scanner.py` + `scanner_test.py`)

- Find all dataset directories in a given root path
- Identify valid dataset structures (containing `document-0.json` files)
- **Only look at uncompressed `.json` files** (ignore `.bz2` files)

#### b. Dataset Model (`dataset.py` + `dataset_test.py`)

- Represent a dataset with:
  - Directory path
  - Name (directory name)
  - JSON document files found
  - Analysis results
- Methods to get document paths and check file existence

#### c. Analyzer (`analyzer.py` + `analyzer_test.py`)

- **Fast scan only**: Check first N lines (default: 100, configurable)
- **No full file parsing** - stop after checking the configured number of lines
- Search strategy:
  - Read file line by line up to the limit
  - Use simple string search for `_RALLYTS` pattern
  - No JSON parsing needed - just check if the string exists in the line
  - Pattern detection using simple `in` operator or regex: `_RALLYTS\d+`
- If marker found in any line within the limit, mark dataset as positive

#### d. Reporter (`reporter.py` + `reporter_test.py`)

- Output formats:
  1. **Human-readable** (default): Table or list format
  2. **JSON**: Machine-readable output
  3. **CSV**: For spreadsheet import
- Information to report:
  - Dataset name
  - Has markers: Yes/No
  - Number of lines scanned per file
  - Sample of marker patterns found (optional)
  - Scan duration (optional)

#### e. CLI Interface (`cli.py` + `cli_test.py`, `__main__.py`)

- Arguments:
  - `directories`: One or more paths to scan (positional)
  - `--lines N`: Number of lines to check per file (default: 100)
  - `--format`: Output format (text, json, csv)
  - `--verbose`: Show detailed progress
  - `--parallel`: Use multiprocessing for faster analysis (optional)

### 3. Implementation Phases

#### Phase 1: MVP (Minimum Viable Product) ⭐

1. Basic CLI with single directory argument
2. Scanner to identify dataset directories with `.json` files
3. Fast analyzer that checks first 100 lines of each `.json` file
4. Simple string search for `_RALLYTS` (no regex needed initially)
5. Text output showing dataset name and Yes/No for markers
6. Basic error handling
7. Co-located tests for each module

#### Phase 2: Enhanced Features (Optional Future Work)

1. Support multiple directories
2. Configurable line limit
3. JSON and CSV output formats
4. Progress indicators for long scans
5. Parallel processing for multiple datasets
6. Better error messages and validation
7. Expand test coverage

### 4. Key Technical Decisions

#### Dependencies

- **Minimal dependencies** - prefer stdlib
- `argparse` for CLI (stdlib)
- Standard library only for core functionality
- `pytest` for testing (already available via your Nix setup)
- Optional: `rich` for better terminal output (Phase 2)

#### Testing Strategy

- Co-located test files using `_test.py` suffix (pytest convention)
- Each module has its test file right next to it
- Easy to find and maintain tests
- Use `pytest` as the test runner
- Test file naming: `<module>_test.py` (e.g., `analyzer.py` → `analyzer_test.py`)

#### File Reading Strategy

- **Simple and fast**: Read line by line, stop early
- Use `open()` with text mode for `.json` files
- **No JSON parsing** - just search for the string `_RALLYTS` in each line
- Count lines and stop at the configured limit (default 100)
- Skip files that can't be read (with warning)

#### Performance Considerations

- Minimal memory usage - never load entire files
- Early termination when marker is found
- Fast string matching (simple `'_RALLYTS' in line`)
- Optional multiprocessing for analyzing multiple datasets in parallel

### 5. Example CLI Usage

```bash
# Basic usage - scan one directory
rally-data-analyzer /path/to/datasets

# Scan with custom line limit
rally-data-analyzer /path/to/datasets --lines 200

# Multiple directories
rally-data-analyzer /path/to/datasets1 /path/to/datasets2

# JSON output for automation
rally-data-analyzer /path/to/datasets --format json > results.json

# Verbose mode
rally-data-analyzer /path/to/datasets --verbose

# Run tests
pytest src/rally_data_analyzer/
```

### 6. Example Output

#### Text Format

```
Rally Dataset Analysis
=====================

Dataset: apache-access-logs
  Status: ✓ Contains _RALLYTS markers
  Files checked: document-0.json (100 lines)

Dataset: nginx-error-logs
  Status: ✗ No _RALLYTS markers found
  Files checked: document-0.json (100 lines)

...

Summary: 12/18 datasets contain _RALLYTS markers
```

#### JSON Format

```json
{
  "scan_date": "2025-10-22T...",
  "scan_config": {
    "lines_per_file": 100
  },
  "datasets": [
    {
      "name": "apache-access-logs",
      "path": "/path/to/apache-access-logs",
      "has_markers": true,
      "files_scanned": ["document-0.json"],
      "lines_checked": 100
    }
  ],
  "summary": {
    "total_datasets": 18,
    "with_markers": 12,
    "without_markers": 6
  }
}
```

## Dataset Structure Reference

The tool is designed to work with Rally dataset directories that look like:

```
datasets/
├── apache-access-logs/
│   ├── document-0.json          # ← Scan this
│   ├── document-0.json.bz2      # ← Ignore
│   └── document-0.json.offset   # ← Ignore
└── nginx-error-logs/
    ├── document-0.json          # ← Scan this
    ├── document-0.json.bz2      # ← Ignore
    └── document-0.json.offset   # ← Ignore
```

### Document Format

Each `.json` file contains one JSON document per line:

```json
{"fileset": {"name": "access"}, "message": "10.12.9.197 - brownantonio [_RALLYTS023<%d/%b/%Y:%H:%M:%S +0000>] \"GET / HTTP/1.1\" 200 1203", ...}
```

The `_RALLYTS` markers appear in string values within the JSON documents (typically in the `message` field).
