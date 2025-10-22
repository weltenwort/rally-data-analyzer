"""Scanner module for finding Rally dataset directories and document files."""

import re
from pathlib import Path


def find_document_files(directory: Path) -> list[Path]:
    """
    Find all document-N.json files in the given directory.
    
    Args:
        directory: Path to the directory to scan
        
    Returns:
        List of Path objects for document-N.json files, sorted by filename
        Returns empty list if directory doesn't exist or has no matching files
    """
    # Check if directory exists
    if not directory.exists() or not directory.is_dir():
        return []
    
    # Pattern to match document-N.json files (N is a number)
    pattern = re.compile(r'^document-\d+\.json$')
    
    # Find all matching files
    matching_files = [
        f for f in directory.iterdir()
        if f.is_file() and pattern.match(f.name)
    ]
    
    # Sort by filename to ensure consistent ordering
    return sorted(matching_files)


def is_valid_dataset(directory: Path) -> bool:
    """
    Check if a directory is a valid Rally dataset.
    
    A valid dataset contains at least one document-N.json file.
    
    Args:
        directory: Path to the directory to check
        
    Returns:
        True if the directory contains at least one document-N.json file
    """
    document_files = find_document_files(directory)
    return len(document_files) > 0
