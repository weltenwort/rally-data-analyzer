"""Tests for the CLI module."""

import sys
from pathlib import Path

import pytest

from rally_data_analyzer.cli import main, parse_args


def test_parse_args_single_directory() -> None:
    """Test parsing arguments with a single directory."""
    args = parse_args(["/path/to/dataset"])
    
    assert len(args.directories) == 1
    assert args.directories[0] == "/path/to/dataset"


def test_parse_args_multiple_directories() -> None:
    """Test parsing arguments with multiple directories."""
    args = parse_args(["/path/to/dataset1", "/path/to/dataset2", "/path/to/dataset3"])
    
    assert len(args.directories) == 3
    assert args.directories[0] == "/path/to/dataset1"
    assert args.directories[1] == "/path/to/dataset2"
    assert args.directories[2] == "/path/to/dataset3"


def test_parse_args_no_directories() -> None:
    """Test that parse_args exits when no directories provided."""
    with pytest.raises(SystemExit):
        parse_args([])


def test_main_with_valid_dataset(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with a valid dataset containing markers."""
    # Create a dataset directory with document file
    dataset_dir = tmp_path / "test-dataset"
    dataset_dir.mkdir()
    doc_file = dataset_dir / "document-0.json"
    doc_file.write_text('{"message": "test _RALLYTS123"}\n')
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", ["rally-data-analyzer", str(dataset_dir)])
    
    # Run main
    exit_code = main()
    
    # Check output
    captured = capsys.readouterr()
    assert "test-dataset" in captured.out
    assert "✓" in captured.out or "Contains _RALLYTS markers" in captured.out
    assert exit_code == 0


def test_main_with_dataset_without_markers(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with a dataset without markers."""
    # Create a dataset directory with document file (no markers)
    dataset_dir = tmp_path / "clean-dataset"
    dataset_dir.mkdir()
    doc_file = dataset_dir / "document-0.json"
    doc_file.write_text('{"message": "test without markers"}\n')
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", ["rally-data-analyzer", str(dataset_dir)])
    
    # Run main
    exit_code = main()
    
    # Check output
    captured = capsys.readouterr()
    assert "clean-dataset" in captured.out
    assert "✗" in captured.out or "No _RALLYTS markers" in captured.out
    assert exit_code == 0


def test_main_with_multiple_datasets(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with multiple datasets."""
    # Create first dataset with markers
    dataset1_dir = tmp_path / "dataset1"
    dataset1_dir.mkdir()
    (dataset1_dir / "document-0.json").write_text('{"message": "_RALLYTS456"}\n')
    
    # Create second dataset without markers
    dataset2_dir = tmp_path / "dataset2"
    dataset2_dir.mkdir()
    (dataset2_dir / "document-0.json").write_text('{"message": "no markers"}\n')
    
    # Mock sys.argv
    monkeypatch.setattr(
        sys, "argv",
        ["rally-data-analyzer", str(dataset1_dir), str(dataset2_dir)]
    )
    
    # Run main
    exit_code = main()
    
    # Check output
    captured = capsys.readouterr()
    assert "dataset1" in captured.out
    assert "dataset2" in captured.out
    assert "1/2" in captured.out  # Summary
    assert exit_code == 0


def test_main_with_invalid_directory(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with an invalid directory (no document files)."""
    # Create an empty directory
    empty_dir = tmp_path / "empty-dataset"
    empty_dir.mkdir()
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", ["rally-data-analyzer", str(empty_dir)])
    
    # Run main
    exit_code = main()
    
    # Check output - should have warning about invalid dataset (on stderr)
    captured = capsys.readouterr()
    assert "Warning" in captured.err or "Skipping" in captured.err or "not a valid dataset" in captured.err
    assert exit_code == 0  # Should still exit cleanly


def test_main_with_nonexistent_directory(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with a non-existent directory."""
    nonexistent = tmp_path / "nonexistent"
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", ["rally-data-analyzer", str(nonexistent)])
    
    # Run main
    exit_code = main()
    
    # Check output - should have warning about nonexistent directory (on stderr)
    captured = capsys.readouterr()
    assert "Warning" in captured.err or "does not exist" in captured.err
    assert exit_code == 0  # Should still exit cleanly


def test_main_with_mix_of_valid_and_invalid(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with mix of valid and invalid directories."""
    # Create valid dataset
    valid_dir = tmp_path / "valid-dataset"
    valid_dir.mkdir()
    (valid_dir / "document-0.json").write_text('{"message": "test"}\n')
    
    # Create invalid directory (empty)
    invalid_dir = tmp_path / "invalid-dataset"
    invalid_dir.mkdir()
    
    # Mock sys.argv
    monkeypatch.setattr(
        sys, "argv",
        ["rally-data-analyzer", str(valid_dir), str(invalid_dir)]
    )
    
    # Run main
    exit_code = main()
    
    # Check output - should process valid and warn about invalid
    captured = capsys.readouterr()
    assert "valid-dataset" in captured.out
    assert exit_code == 0


def test_main_with_multiple_document_files(tmp_path: Path, monkeypatch, capsys) -> None:
    """Test main function with dataset containing multiple document files."""
    # Create dataset with multiple document files
    dataset_dir = tmp_path / "multi-doc-dataset"
    dataset_dir.mkdir()
    (dataset_dir / "document-0.json").write_text('{"message": "no marker"}\n')
    (dataset_dir / "document-1.json").write_text('{"message": "_RALLYTS789"}\n')
    (dataset_dir / "document-2.json").write_text('{"message": "no marker"}\n')
    
    # Mock sys.argv
    monkeypatch.setattr(sys, "argv", ["rally-data-analyzer", str(dataset_dir)])
    
    # Run main
    exit_code = main()
    
    # Check output - should find marker
    captured = capsys.readouterr()
    assert "multi-doc-dataset" in captured.out
    assert "✓" in captured.out or "Contains _RALLYTS markers" in captured.out
    assert exit_code == 0
