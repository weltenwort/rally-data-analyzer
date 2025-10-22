"""Command-line interface for the Rally Data Analyzer."""

import argparse
import sys
from pathlib import Path

from rally_data_analyzer.analyzer import analyze_dataset
from rally_data_analyzer.dataset import Dataset
from rally_data_analyzer.reporter import format_text_output
from rally_data_analyzer.scanner import find_document_files, is_valid_dataset


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Args:
        args: List of command-line arguments (for testing). If None, uses sys.argv
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog="rally-data-analyzer",
        description="Analyze Rally benchmark datasets for _RALLYTS timestamp markers",
    )
    
    parser.add_argument(
        "directories",
        nargs="+",
        help="One or more dataset directories to analyze",
    )
    
    return parser.parse_args(args)


def main() -> int:
    """
    Main entry point for the CLI.
    
    Returns:
        Exit code (0 for success)
    """
    # Parse arguments
    args = parse_args()
    
    # Process each directory
    datasets = []
    
    for directory_str in args.directories:
        directory = Path(directory_str)
        
        # Check if directory is valid
        if not directory.exists():
            print(f"Warning: Directory does not exist: {directory}", file=sys.stderr)
            continue
        
        if not directory.is_dir():
            print(f"Warning: Not a directory: {directory}", file=sys.stderr)
            continue
        
        # Check if it's a valid dataset
        if not is_valid_dataset(directory):
            print(f"Warning: Skipping '{directory.name}' - not a valid dataset (no document-N.json files found)", file=sys.stderr)
            continue
        
        # Find document files
        document_files = find_document_files(directory)
        
        # Create dataset object
        dataset = Dataset(path=directory, document_files=document_files)
        
        # Analyze the dataset
        analyze_dataset(dataset)
        
        # Add to results
        datasets.append(dataset)
    
    # Generate and print report
    output = format_text_output(datasets)
    print(output)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
