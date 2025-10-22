"""Tests for the reporter module."""

from pathlib import Path

import pytest

from rally_data_analyzer.dataset import Dataset
from rally_data_analyzer.reporter import format_text_output


def test_format_text_output_single_dataset_with_markers(tmp_path: Path) -> None:
    """Test formatting output for a single dataset with markers."""
    dataset_dir = tmp_path / "apache-logs"
    dataset_dir.mkdir()
    
    doc_file = dataset_dir / "document-0.json"
    dataset = Dataset(path=dataset_dir, document_files=[doc_file])
    dataset.has_markers = True
    
    output = format_text_output([dataset])
    
    assert "Rally Dataset Analysis" in output
    assert "apache-logs" in output
    assert "✓" in output or "Contains _RALLYTS markers" in output
    assert "1/1" in output  # Summary


def test_format_text_output_single_dataset_without_markers(tmp_path: Path) -> None:
    """Test formatting output for a single dataset without markers."""
    dataset_dir = tmp_path / "nginx-logs"
    dataset_dir.mkdir()
    
    doc_file = dataset_dir / "document-0.json"
    dataset = Dataset(path=dataset_dir, document_files=[doc_file])
    dataset.has_markers = False
    
    output = format_text_output([dataset])
    
    assert "Rally Dataset Analysis" in output
    assert "nginx-logs" in output
    assert "✗" in output or "No _RALLYTS markers" in output
    assert "0/1" in output  # Summary


def test_format_text_output_multiple_datasets(tmp_path: Path) -> None:
    """Test formatting output for multiple datasets."""
    # Create first dataset with markers
    dataset1_dir = tmp_path / "apache-logs"
    dataset1_dir.mkdir()
    dataset1 = Dataset(
        path=dataset1_dir,
        document_files=[dataset1_dir / "document-0.json"]
    )
    dataset1.has_markers = True
    
    # Create second dataset without markers
    dataset2_dir = tmp_path / "nginx-logs"
    dataset2_dir.mkdir()
    dataset2 = Dataset(
        path=dataset2_dir,
        document_files=[dataset2_dir / "document-0.json"]
    )
    dataset2.has_markers = False
    
    # Create third dataset with markers
    dataset3_dir = tmp_path / "elastic-logs"
    dataset3_dir.mkdir()
    dataset3 = Dataset(
        path=dataset3_dir,
        document_files=[dataset3_dir / "document-0.json"]
    )
    dataset3.has_markers = True
    
    output = format_text_output([dataset1, dataset2, dataset3])
    
    # Check all dataset names appear
    assert "apache-logs" in output
    assert "nginx-logs" in output
    assert "elastic-logs" in output
    
    # Check summary
    assert "2/3" in output


def test_format_text_output_empty_list() -> None:
    """Test formatting output for empty dataset list."""
    output = format_text_output([])
    
    assert "Rally Dataset Analysis" in output
    assert "0/0" in output  # Summary


def test_format_text_output_all_with_markers(tmp_path: Path) -> None:
    """Test formatting when all datasets have markers."""
    datasets = []
    for i in range(5):
        dataset_dir = tmp_path / f"dataset-{i}"
        dataset_dir.mkdir()
        dataset = Dataset(
            path=dataset_dir,
            document_files=[dataset_dir / "document-0.json"]
        )
        dataset.has_markers = True
        datasets.append(dataset)
    
    output = format_text_output(datasets)
    
    assert "5/5" in output


def test_format_text_output_all_without_markers(tmp_path: Path) -> None:
    """Test formatting when no datasets have markers."""
    datasets = []
    for i in range(3):
        dataset_dir = tmp_path / f"dataset-{i}"
        dataset_dir.mkdir()
        dataset = Dataset(
            path=dataset_dir,
            document_files=[dataset_dir / "document-0.json"]
        )
        dataset.has_markers = False
        datasets.append(dataset)
    
    output = format_text_output(datasets)
    
    assert "0/3" in output


def test_format_text_output_includes_header(tmp_path: Path) -> None:
    """Test that output includes proper header."""
    dataset_dir = tmp_path / "test-dataset"
    dataset_dir.mkdir()
    dataset = Dataset(
        path=dataset_dir,
        document_files=[dataset_dir / "document-0.json"]
    )
    dataset.has_markers = True
    
    output = format_text_output([dataset])
    
    # Check for header
    lines = output.strip().split('\n')
    assert len(lines) >= 3  # Header, separator, content
    assert "Rally Dataset Analysis" in lines[0]


def test_format_text_output_includes_summary(tmp_path: Path) -> None:
    """Test that output includes summary section."""
    dataset_dir = tmp_path / "test-dataset"
    dataset_dir.mkdir()
    dataset = Dataset(
        path=dataset_dir,
        document_files=[dataset_dir / "document-0.json"]
    )
    dataset.has_markers = False
    
    output = format_text_output([dataset])
    
    # Check for summary
    assert "Summary:" in output
    assert "dataset" in output.lower()


def test_format_text_output_dataset_with_none_markers(tmp_path: Path) -> None:
    """Test handling dataset with has_markers = None (not analyzed)."""
    dataset_dir = tmp_path / "test-dataset"
    dataset_dir.mkdir()
    dataset = Dataset(
        path=dataset_dir,
        document_files=[dataset_dir / "document-0.json"]
    )
    dataset.has_markers = None  # Not analyzed
    
    output = format_text_output([dataset])
    
    # Should handle gracefully, treating as no markers
    assert "test-dataset" in output
