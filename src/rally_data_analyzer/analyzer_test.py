"""Tests for the analyzer module."""

from pathlib import Path

import pytest

from rally_data_analyzer.analyzer import analyze_dataset, scan_file_for_marker
from rally_data_analyzer.dataset import Dataset


def test_scan_file_marker_in_first_line(tmp_path: Path) -> None:
    """Test detecting marker in the first line of a file."""
    test_file = tmp_path / "document-0.json"
    test_file.write_text('{"message": "test _RALLYTS123 marker"}\n')
    
    result = scan_file_for_marker(test_file)
    assert result is True


def test_scan_file_marker_in_middle_line(tmp_path: Path) -> None:
    """Test detecting marker in the middle of a file."""
    test_file = tmp_path / "document-0.json"
    lines = [
        '{"message": "line 1"}\n',
        '{"message": "line 2"}\n',
        '{"message": "line with _RALLYTS456 marker"}\n',
        '{"message": "line 4"}\n',
    ]
    test_file.write_text(''.join(lines))
    
    result = scan_file_for_marker(test_file, max_lines=100)
    assert result is True


def test_scan_file_marker_at_line_limit(tmp_path: Path) -> None:
    """Test detecting marker exactly at the line limit."""
    test_file = tmp_path / "document-0.json"
    lines = ['{"message": "no marker"}\n'] * 49
    lines.append('{"message": "marker here _RALLYTS789"}\n')  # Line 50
    test_file.write_text(''.join(lines))
    
    result = scan_file_for_marker(test_file, max_lines=50)
    assert result is True


def test_scan_file_marker_beyond_line_limit(tmp_path: Path) -> None:
    """Test that marker beyond line limit is not detected."""
    test_file = tmp_path / "document-0.json"
    lines = ['{"message": "no marker"}\n'] * 100
    lines.append('{"message": "marker here _RALLYTS999"}\n')  # Line 101
    test_file.write_text(''.join(lines))
    
    result = scan_file_for_marker(test_file, max_lines=100)
    assert result is False


def test_scan_file_no_marker(tmp_path: Path) -> None:
    """Test file without any marker."""
    test_file = tmp_path / "document-0.json"
    lines = ['{"message": "no marker here"}\n'] * 50
    test_file.write_text(''.join(lines))
    
    result = scan_file_for_marker(test_file)
    assert result is False


def test_scan_file_multiple_markers_stops_at_first(tmp_path: Path) -> None:
    """Test that scanning stops at first marker found."""
    test_file = tmp_path / "document-0.json"
    lines = [
        '{"message": "first marker _RALLYTS111"}\n',
        '{"message": "second marker _RALLYTS222"}\n',
    ]
    test_file.write_text(''.join(lines))
    
    result = scan_file_for_marker(test_file)
    assert result is True


def test_scan_file_nonexistent_file(tmp_path: Path) -> None:
    """Test handling of non-existent file."""
    nonexistent = tmp_path / "nonexistent.json"
    
    result = scan_file_for_marker(nonexistent)
    assert result is False


def test_scan_file_permission_error(tmp_path: Path) -> None:
    """Test handling of file permission errors."""
    test_file = tmp_path / "document-0.json"
    test_file.write_text('{"message": "test"}')
    test_file.chmod(0o000)  # Remove all permissions
    
    try:
        result = scan_file_for_marker(test_file)
        assert result is False
    finally:
        test_file.chmod(0o644)  # Restore permissions for cleanup


def test_scan_file_with_various_marker_formats(tmp_path: Path) -> None:
    """Test detection of various _RALLYTS marker formats."""
    test_cases = [
        "_RALLYTS0",
        "_RALLYTS123",
        "_RALLYTS999999",
        "prefix_RALLYTS123suffix",
        '  "_RALLYTS456"  ',
    ]
    
    for i, marker_text in enumerate(test_cases):
        test_file = tmp_path / f"document-{i}.json"
        test_file.write_text(f'{{"message": "{marker_text}"}}\n')
        
        result = scan_file_for_marker(test_file)
        assert result is True, f"Failed to detect marker: {marker_text}"


def test_analyze_dataset_with_marker_in_first_file(tmp_path: Path) -> None:
    """Test analyzing dataset with marker in first document file."""
    doc0 = tmp_path / "document-0.json"
    doc1 = tmp_path / "document-1.json"
    
    doc0.write_text('{"message": "has _RALLYTS123"}\n')
    doc1.write_text('{"message": "no marker"}\n')
    
    dataset = Dataset(path=tmp_path, document_files=[doc0, doc1])
    result = analyze_dataset(dataset)
    
    assert result is True
    assert dataset.has_markers is True


def test_analyze_dataset_with_marker_in_second_file(tmp_path: Path) -> None:
    """Test analyzing dataset with marker only in second file."""
    doc0 = tmp_path / "document-0.json"
    doc1 = tmp_path / "document-1.json"
    
    doc0.write_text('{"message": "no marker"}\n')
    doc1.write_text('{"message": "has _RALLYTS456"}\n')
    
    dataset = Dataset(path=tmp_path, document_files=[doc0, doc1])
    result = analyze_dataset(dataset)
    
    assert result is True
    assert dataset.has_markers is True


def test_analyze_dataset_no_markers(tmp_path: Path) -> None:
    """Test analyzing dataset with no markers in any file."""
    doc0 = tmp_path / "document-0.json"
    doc1 = tmp_path / "document-1.json"
    
    doc0.write_text('{"message": "no marker"}\n')
    doc1.write_text('{"message": "still no marker"}\n')
    
    dataset = Dataset(path=tmp_path, document_files=[doc0, doc1])
    result = analyze_dataset(dataset)
    
    assert result is False
    assert dataset.has_markers is False


def test_analyze_dataset_empty_files_list(tmp_path: Path) -> None:
    """Test analyzing dataset with no document files."""
    dataset = Dataset(path=tmp_path, document_files=[])
    result = analyze_dataset(dataset)
    
    assert result is False
    assert dataset.has_markers is False


def test_analyze_dataset_stops_after_finding_marker(tmp_path: Path) -> None:
    """Test that analysis stops immediately when marker is found."""
    doc0 = tmp_path / "document-0.json"
    doc1 = tmp_path / "document-1.json"
    
    doc0.write_text('{"message": "has _RALLYTS789"}\n')
    # doc1 doesn't need to exist or be read if we find marker in doc0
    
    dataset = Dataset(path=tmp_path, document_files=[doc0, doc1])
    result = analyze_dataset(dataset)
    
    assert result is True
    assert dataset.has_markers is True


def test_analyze_dataset_custom_max_lines(tmp_path: Path) -> None:
    """Test analyzing dataset with custom max_lines parameter."""
    doc0 = tmp_path / "document-0.json"
    lines = ['{"message": "no marker"}\n'] * 10
    lines.append('{"message": "marker _RALLYTS321"}\n')  # Line 11
    doc0.write_text(''.join(lines))
    
    dataset = Dataset(path=tmp_path, document_files=[doc0])
    
    # Should not find marker with max_lines=10
    result = analyze_dataset(dataset, max_lines=10)
    assert result is False
    
    # Should find marker with max_lines=20
    dataset.has_markers = None  # Reset
    result = analyze_dataset(dataset, max_lines=20)
    assert result is True
