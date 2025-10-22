# Phase 1: MVP Implementation Plan

## Date: October 22, 2025

## Clarified Requirements

### 1. Dataset Detection Strategy

- **Look for directories that directly contain `document-0.json` files**
- The scanner will check each provided directory path to see if it contains `document-N.json` files
- No recursive directory traversal needed
- User can pass multiple directories using shell glob patterns externally (e.g., `rally-data-analyzer /path/to/datasets/*`)
- Each directory passed is treated as a potential dataset directory

### 2. Multiple Document Files per Dataset

- **Check ALL `document-N.json` files** found in a dataset directory
- Pattern: `document-0.json`, `document-1.json`, `document-2.json`, etc.
- If the `_RALLYTS` marker is found in ANY document file, the entire dataset is marked as "has markers"

### 3. Behavior After Finding Marker

- **Stop scanning immediately** when `_RALLYTS` is found
- Mark the dataset as "has markers"
- Move to the next dataset
- This optimizes for speed - we only need to know if markers exist, not count them

### 4. Python Package Structure

- **Use `uv` to initialize the project**
- Create `pyproject.toml` via `uv init`
- Project name: `rally-data-analyzer`
- Package name: `rally_data_analyzer`

### 5. Entry Point for CLI

- Tool should be invokable as: **`rally-data-analyzer`**
- This will be configured as a script entry point in `pyproject.toml`
- Points to: `rally_data_analyzer.cli:main`

### 6. Test Data

- **Create minimal mock test data** in test files
- Use pytest's `tmp_path` fixture to create temporary test datasets
- Mock structure:
  - Create temp directories
  - Create `document-0.json` files with sample data
  - Some with `_RALLYTS` markers, some without

## Implementation Steps

### Step 1: Project Initialization

1. Use `uv init` to create basic Python project structure
2. Configure `pyproject.toml` with:
   - Project metadata
   - Script entry point: `rally-data-analyzer`
   - Test dependencies (pytest)
3. Create `src/rally_data_analyzer/` directory structure

### Step 2: Core Module Implementation

Implement modules in this order (test-driven):

#### A. `scanner.py` + `scanner_test.py`

**Purpose**: Find and validate dataset directories

**Functions**:

- `find_document_files(directory: Path) -> list[Path]`
  - Returns list of all `document-N.json` files in the directory
  - Pattern match: `document-0.json`, `document-1.json`, etc.
  - Ignores `.bz2` and other compressed files
- `is_valid_dataset(directory: Path) -> bool`
  - Returns True if directory contains at least one `document-N.json` file

**Test cases**:

- Directory with `document-0.json` → valid
- Directory with `document-0.json`, `document-1.json` → valid, returns both
- Directory with only `document-0.json.bz2` → invalid
- Empty directory → invalid
- Non-existent directory → invalid

#### B. `dataset.py` + `dataset_test.py`

**Purpose**: Represent a dataset with its properties

**Class**: `Dataset`

```python
@dataclass
class Dataset:
    path: Path
    name: str
    document_files: list[Path]
    has_markers: bool | None = None
```

**Methods**:

- `__init__(path: Path, document_files: list[Path])`
- `name` property: returns `path.name`

**Test cases**:

- Create dataset with path and files
- Verify name extraction from path
- Verify initial `has_markers` is None

#### C. `analyzer.py` + `analyzer_test.py`

**Purpose**: Fast scan for `_RALLYTS` markers

**Functions**:

- `scan_file_for_marker(file_path: Path, max_lines: int = 100) -> bool`

  - Opens file in text mode
  - Reads line by line up to `max_lines`
  - Returns True immediately if `_RALLYTS` found in any line
  - Returns False if marker not found within limit
  - Handles file read errors gracefully

- `analyze_dataset(dataset: Dataset, max_lines: int = 100) -> bool`
  - Iterates through all document files in the dataset
  - Calls `scan_file_for_marker` on each
  - Returns True immediately when first marker found
  - Returns False if no markers found in any file
  - Updates `dataset.has_markers` field

**Test cases**:

- File with marker in first line → True
- File with marker in line 50 → True
- File with marker in line 101 (with max_lines=100) → False
- File without marker → False
- Dataset with marker in document-0.json → True
- Dataset with marker in document-1.json only → True
- Dataset with no markers in any file → False
- Handle file read errors gracefully

#### D. `reporter.py` + `reporter_test.py`

**Purpose**: Format and display results

**Functions**:

- `format_text_output(datasets: list[Dataset]) -> str`
  - Creates human-readable text output
  - Shows each dataset with status (✓ or ✗)
  - Shows summary statistics

**Format**:

```
Rally Dataset Analysis
=====================

Dataset: apache-access-logs
  Status: ✓ Contains _RALLYTS markers

Dataset: nginx-error-logs
  Status: ✗ No _RALLYTS markers found

Summary: 1/2 datasets contain _RALLYTS markers
```

**Test cases**:

- Format single dataset with markers
- Format single dataset without markers
- Format multiple datasets
- Verify summary counts

#### E. `cli.py` + `cli_test.py` + `__main__.py`

**Purpose**: Command-line interface

**`cli.py` - Function**: `main()`

- Parse arguments using `argparse`:
  - `directories`: List of directory paths (positional, nargs='+')
- For each directory:
  - Call `scanner.find_document_files()`
  - Skip if not a valid dataset
  - Create `Dataset` object
  - Call `analyzer.analyze_dataset()`
- Collect results and call `reporter.format_text_output()`
- Print output
- Basic error handling with informative messages

**`__main__.py`**:

```python
from rally_data_analyzer.cli import main

if __name__ == "__main__":
    main()
```

**Test cases**:

- CLI with single valid dataset
- CLI with multiple datasets
- CLI with invalid directory (should skip gracefully)
- CLI with no arguments (should show error)

### Step 3: Error Handling

- File not found → Skip with warning
- Permission denied → Skip with warning
- Invalid UTF-8 in file → Skip with warning
- No datasets found → Show message and exit cleanly

### Step 4: Testing Strategy

- Write tests first (TDD approach)
- Use `pytest` fixtures for temp directories
- Mock file system for edge cases
- Aim for good coverage of happy path and error cases

## File Structure After Phase 1

```
rally-data-analyzer/
├── flake.nix
├── pyproject.toml              # ← Created by uv
├── README.md
├── PLAN.md
├── PHASE1_PLAN.md             # ← This file
└── src/
    └── rally_data_analyzer/
        ├── __init__.py
        ├── __main__.py
        ├── cli.py
        ├── cli_test.py
        ├── analyzer.py
        ├── analyzer_test.py
        ├── dataset.py
        ├── dataset_test.py
        ├── scanner.py
        ├── scanner_test.py
        ├── reporter.py
        └── reporter_test.py
```

## Success Criteria for Phase 1

- [ ] Project initialized with `uv`
- [ ] All modules implemented with co-located tests
- [ ] CLI accepts one or more directory arguments
- [ ] Scanner finds `document-N.json` files in directories
- [ ] Analyzer scans up to 100 lines per file for `_RALLYTS`
- [ ] Analyzer stops immediately when marker found
- [ ] Reporter outputs human-readable text format
- [ ] Basic error handling for common issues
- [ ] All tests pass
- [ ] Tool can be run as `rally-data-analyzer <directory>...`

## Example Usage (Phase 1)

```bash
# Single dataset directory
rally-data-analyzer /path/to/apache-logs

# Multiple dataset directories
rally-data-analyzer /path/to/apache-logs /path/to/nginx-logs

# Using shell glob (handled by shell, not the tool)
rally-data-analyzer /path/to/datasets/*

# Run tests
pytest src/rally_data_analyzer/
```
