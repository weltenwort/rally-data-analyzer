"""Reporter module for formatting and displaying analysis results."""

from rally_data_analyzer.dataset import Dataset


def format_text_output(datasets: list[Dataset]) -> str:
    """
    Format analysis results as human-readable text.
    
    Args:
        datasets: List of analyzed Dataset objects
        
    Returns:
        Formatted text output string
    """
    lines = []
    
    # Header
    lines.append("Rally Dataset Analysis")
    lines.append("=" * 50)
    lines.append("")
    
    # Dataset results
    if not datasets:
        lines.append("No datasets analyzed.")
        lines.append("")
    else:
        for dataset in datasets:
            lines.append(f"Dataset: {dataset.name}")
            
            # Determine status
            if dataset.has_markers:
                status = "✓ Contains _RALLYTS markers"
            else:
                status = "✗ No _RALLYTS markers found"
            
            lines.append(f"  Status: {status}")
            lines.append("")
    
    # Summary
    total = len(datasets)
    with_markers = sum(1 for d in datasets if d.has_markers)
    
    lines.append(f"Summary: {with_markers}/{total} datasets contain _RALLYTS markers")
    
    return '\n'.join(lines)
