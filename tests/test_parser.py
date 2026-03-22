"""Tests for PDF parser."""

import pytest
from pathlib import Path

from pdf2pptx.parser import PDFParser, PDFDocument, PageContent


class TestPDFParser:
    """Test PDF parsing functionality."""

    def test_parser_init(self):
        """Test parser initialization."""
        parser = PDFParser()
        assert parser.dpi == 300

    def test_parser_custom_dpi(self):
        """Test parser with custom DPI."""
        parser = PDFParser(dpi=600)
        assert parser.dpi == 600

    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file."""
        parser = PDFParser()
        with pytest.raises(FileNotFoundError):
            parser.parse("nonexistent.pdf")
