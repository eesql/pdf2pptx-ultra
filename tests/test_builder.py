"""Tests for PPTX builder."""

import pytest
from pathlib import Path

from pdf2pptx.builder import PPTXBuilder, ConversionResult
from pdf2pptx.parser import PDFDocument, PageContent
from pdf2pptx.config import Config


class TestPPTXBuilder:
    """Test PPTX building functionality."""

    def test_builder_init(self):
        """Test builder initialization."""
        builder = PPTXBuilder()
        assert builder.config is not None

    def test_builder_with_config(self):
        """Test builder with custom config."""
        config = Config()
        builder = PPTXBuilder(config=config)
        assert builder.config is config

    def test_build_empty_document(self, tmp_path):
        """Test building from empty document."""
        builder = PPTXBuilder()
        
        pdf_doc = PDFDocument(
            file_path="test.pdf",
            page_count=0,
            pages=[],
        )
        
        output_path = tmp_path / "output.pptx"
        result = builder.build(pdf_doc, output_path)
        
        assert result.success == True
        assert result.page_count == 0
        assert output_path.exists()
