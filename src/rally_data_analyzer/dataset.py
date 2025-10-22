"""Dataset module representing a Rally benchmark dataset."""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Dataset:
    """
    Represents a Rally benchmark dataset.
    
    Attributes:
        path: Path to the dataset directory
        document_files: List of document-N.json files found in the dataset
        has_markers: Whether _RALLYTS markers were found (None = not analyzed yet)
    """
    
    path: Path
    document_files: list[Path]
    has_markers: bool | None = None
    
    @property
    def name(self) -> str:
        """Get the dataset name (directory name)."""
        return self.path.name
