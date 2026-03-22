"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path


@pytest.fixture
def sample_pdf_path(tmp_path) -> Path:
    """Create a sample PDF file for testing."""
    # In a real test, this would create an actual PDF
    # For now, just return a path
    return tmp_path / "sample.pdf"


@pytest.fixture
def output_dir(tmp_path) -> Path:
    """Create an output directory for test results."""
    output = tmp_path / "output"
    output.mkdir()
    return output
