"""Analyzer module for detecting _RALLYTS markers in Rally dataset files."""

from pathlib import Path

from rally_data_analyzer.dataset import Dataset


def scan_file_for_marker(file_path: Path, max_lines: int = 100) -> bool:
    """
    Scan a file for _RALLYTS marker within the first N lines.
    
    This function performs a fast scan by reading the file line by line
    and stopping as soon as a marker is found. It does not parse JSON,
    just searches for the _RALLYTS string in each line.
    
    Args:
        file_path: Path to the file to scan
        max_lines: Maximum number of lines to check (default: 100)
        
    Returns:
        True if _RALLYTS marker found within max_lines, False otherwise
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, start=1):
                # Stop if we've reached the line limit
                if line_num > max_lines:
                    break
                
                # Check if the marker exists in this line
                if '_RALLYTS' in line:
                    return True
        
        return False
    
    except (FileNotFoundError, PermissionError, OSError, UnicodeDecodeError):
        # Handle file access errors gracefully
        # Return False to indicate no marker found (can't read file)
        return False


def analyze_dataset(dataset: Dataset, max_lines: int = 100) -> bool:
    """
    Analyze a dataset to determine if it contains _RALLYTS markers.
    
    This function scans all document files in the dataset and stops
    immediately when the first marker is found (optimization for speed).
    Updates the dataset.has_markers field with the result.
    
    Args:
        dataset: Dataset object to analyze
        max_lines: Maximum number of lines to check per file (default: 100)
        
    Returns:
        True if any document file contains _RALLYTS markers, False otherwise
    """
    # If no document files, no markers can be found
    if not dataset.document_files:
        dataset.has_markers = False
        return False
    
    # Scan each document file
    for doc_file in dataset.document_files:
        if scan_file_for_marker(doc_file, max_lines=max_lines):
            # Found a marker - stop immediately
            dataset.has_markers = True
            return True
    
    # No markers found in any file
    dataset.has_markers = False
    return False
