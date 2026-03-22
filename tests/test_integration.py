"""Integration tests for pdf2pptx-ultra."""

import pytest
from pathlib import Path

from pdf2pptx import Converter, Config


class TestIntegration:
    """Integration tests with real PDF files."""

    @pytest.fixture
    def converter(self):
        """Create a converter instance."""
        return Converter()

    def test_sample_report_conversion(self, converter):
        """Test conversion of sample report PDF."""
        pdf_path = Path("examples/sample_report.pdf")
        output_path = Path("examples/test_output.pptx")
        
        if not pdf_path.exists():
            pytest.skip("Sample PDF not found")
        
        result = converter.convert(pdf_path, output_path)
        
        assert result.success == True
        assert result.page_count == 3
        assert result.text_count > 0
        assert output_path.exists()
        
        # Cleanup
        if output_path.exists():
            output_path.unlink()

    def test_table_conversion(self, converter):
        """Test conversion of PDF with tables."""
        pdf_path = Path("examples/table_test.pdf")
        output_path = Path("examples/table_output.pptx")
        
        if not pdf_path.exists():
            pytest.skip("Table test PDF not found")
        
        result = converter.convert(pdf_path, output_path)
        
        assert result.success == True
        assert result.table_count == 2
        assert output_path.exists()
        
        # Cleanup
        if output_path.exists():
            output_path.unlink()

    def test_config_dpi(self):
        """Test that DPI configuration is applied."""
        config = Config()
        config.conversion.dpi = 600
        
        converter = Converter(config=config)
        
        assert converter.config.conversion.dpi == 600
        assert converter.parser.dpi == 600

    def test_config_ai_chart(self):
        """Test AI chart configuration."""
        config = Config()
        config.conversion.enable_ai_chart = True
        
        converter = Converter(config=config)
        
        assert converter.config.conversion.enable_ai_chart == True
