"""Tests for the scanner module."""

from pathlib import Path

import pytest

from rally_data_analyzer.scanner import find_document_files, is_valid_dataset


def test_find_document_files_with_single_file(tmp_path: Path) -> None:
    """Test finding a single document-0.json file."""
    # Create a document file
    doc_file = tmp_path / "document-0.json"
    doc_file.write_text('{"test": "data"}')
    
    # Find document files
    files = find_document_files(tmp_path)
    
    assert len(files) == 1
    assert files[0] == doc_file


def test_find_document_files_with_multiple_files(tmp_path: Path) -> None:
    """Test finding multiple document-N.json files."""
    # Create multiple document files
    doc0 = tmp_path / "document-0.json"
    doc1 = tmp_path / "document-1.json"
    doc2 = tmp_path / "document-2.json"
    
    doc0.write_text('{"test": "data0"}')
    doc1.write_text('{"test": "data1"}')
    doc2.write_text('{"test": "data2"}')
    
    # Find document files
    files = find_document_files(tmp_path)
    
    assert len(files) == 3
    assert doc0 in files
    assert doc1 in files
    assert doc2 in files


def test_find_document_files_ignores_compressed_files(tmp_path: Path) -> None:
    """Test that compressed .bz2 files are ignored."""
    # Create both compressed and uncompressed files
    doc_json = tmp_path / "document-0.json"
    doc_bz2 = tmp_path / "document-0.json.bz2"
    doc_offset = tmp_path / "document-0.json.offset"
    
    doc_json.write_text('{"test": "data"}')
    doc_bz2.write_text("compressed data")
    doc_offset.write_text("offset data")
    
    # Find document files
    files = find_document_files(tmp_path)
    
    # Should only find the .json file
    assert len(files) == 1
    assert files[0] == doc_json


def test_find_document_files_empty_directory(tmp_path: Path) -> None:
    """Test finding files in an empty directory."""
    files = find_document_files(tmp_path)
    assert len(files) == 0


def test_find_document_files_no_matching_files(tmp_path: Path) -> None:
    """Test directory with non-matching files."""
    # Create files that don't match the pattern
    (tmp_path / "other-file.json").write_text('{"test": "data"}')
    (tmp_path / "readme.txt").write_text("readme")
    
    files = find_document_files(tmp_path)
    assert len(files) == 0


def test_find_document_files_nonexistent_directory() -> None:
    """Test handling of non-existent directory."""
    nonexistent = Path("/nonexistent/directory")
    files = find_document_files(nonexistent)
    assert len(files) == 0


def test_is_valid_dataset_with_document_file(tmp_path: Path) -> None:
    """Test that a directory with document-0.json is valid."""
    doc_file = tmp_path / "document-0.json"
    doc_file.write_text('{"test": "data"}')
    
    assert is_valid_dataset(tmp_path) is True


def test_is_valid_dataset_with_multiple_documents(tmp_path: Path) -> None:
    """Test that a directory with multiple document files is valid."""
    (tmp_path / "document-0.json").write_text('{"test": "data0"}')
    (tmp_path / "document-1.json").write_text('{"test": "data1"}')
    
    assert is_valid_dataset(tmp_path) is True


def test_is_valid_dataset_empty_directory(tmp_path: Path) -> None:
    """Test that an empty directory is not valid."""
    assert is_valid_dataset(tmp_path) is False


def test_is_valid_dataset_only_compressed_files(tmp_path: Path) -> None:
    """Test that a directory with only compressed files is not valid."""
    (tmp_path / "document-0.json.bz2").write_text("compressed")
    
    assert is_valid_dataset(tmp_path) is False


def test_is_valid_dataset_nonexistent_directory() -> None:
    """Test that a non-existent directory is not valid."""
    nonexistent = Path("/nonexistent/directory")
    assert is_valid_dataset(nonexistent) is False


def test_find_document_files_returns_sorted_list(tmp_path: Path) -> None:
    """Test that document files are returned in sorted order."""
    # Create files in non-sequential order
    (tmp_path / "document-2.json").write_text('{"test": "data2"}')
    (tmp_path / "document-0.json").write_text('{"test": "data0"}')
    (tmp_path / "document-1.json").write_text('{"test": "data1"}')
    
    files = find_document_files(tmp_path)
    
    # Extract the numbers and verify they're sorted
    file_names = [f.name for f in files]
    assert file_names == ["document-0.json", "document-1.json", "document-2.json"]
