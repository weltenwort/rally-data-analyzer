"""Tests for the dataset module."""

from pathlib import Path

import pytest

from rally_data_analyzer.dataset import Dataset


def test_dataset_creation(tmp_path: Path) -> None:
    """Test creating a Dataset instance."""
    doc_files = [tmp_path / "document-0.json", tmp_path / "document-1.json"]
    
    dataset = Dataset(
        path=tmp_path,
        document_files=doc_files
    )
    
    assert dataset.path == tmp_path
    assert dataset.document_files == doc_files
    assert dataset.has_markers is None


def test_dataset_name_property(tmp_path: Path) -> None:
    """Test that name property returns directory name."""
    dataset_dir = tmp_path / "apache-access-logs"
    dataset_dir.mkdir()
    
    doc_files = [dataset_dir / "document-0.json"]
    dataset = Dataset(path=dataset_dir, document_files=doc_files)
    
    assert dataset.name == "apache-access-logs"


def test_dataset_has_markers_can_be_set(tmp_path: Path) -> None:
    """Test that has_markers can be set after creation."""
    doc_files = [tmp_path / "document-0.json"]
    dataset = Dataset(path=tmp_path, document_files=doc_files)
    
    assert dataset.has_markers is None
    
    dataset.has_markers = True
    assert dataset.has_markers is True
    
    dataset.has_markers = False
    assert dataset.has_markers is False


def test_dataset_with_empty_document_files(tmp_path: Path) -> None:
    """Test creating a dataset with no document files."""
    dataset = Dataset(path=tmp_path, document_files=[])
    
    assert dataset.path == tmp_path
    assert dataset.document_files == []
    assert dataset.has_markers is None


def test_dataset_equality(tmp_path: Path) -> None:
    """Test that datasets with same data are equal."""
    doc_files = [tmp_path / "document-0.json"]
    
    dataset1 = Dataset(path=tmp_path, document_files=doc_files)
    dataset2 = Dataset(path=tmp_path, document_files=doc_files)
    
    assert dataset1 == dataset2


def test_dataset_string_representation(tmp_path: Path) -> None:
    """Test string representation of Dataset."""
    dataset_dir = tmp_path / "test-dataset"
    dataset_dir.mkdir()
    
    doc_files = [dataset_dir / "document-0.json"]
    dataset = Dataset(path=dataset_dir, document_files=doc_files)
    
    str_repr = str(dataset)
    assert "test-dataset" in str_repr
