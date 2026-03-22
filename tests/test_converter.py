"""Tests for pdf2pptx-ultra converter."""

import pytest
from pathlib import Path

from pdf2pptx import Converter, Config
from pdf2pptx.converter import ConversionResult


class TestConfig:
    """Test configuration loading."""

    def test_default_config(self):
        """Test default configuration values."""
        config = Config()
        assert config.conversion.dpi == 300
        assert config.conversion.enable_ai_chart == False
        assert len(config.fonts.fallback_chain) > 0

    def test_config_from_env(self, monkeypatch):
        """Test configuration from environment variables."""
        monkeypatch.setenv("PDF2PPTX_DPI", "600")
        monkeypatch.setenv("PDF2PPTX_AI_CHART", "true")
        
        config = Config.from_env()
        assert config.conversion.dpi == 600
        assert config.conversion.enable_ai_chart == True


class TestConverter:
    """Test converter functionality."""

    def test_converter_init(self):
        """Test converter initialization."""
        converter = Converter()
        assert converter.config is not None
        assert converter.parser is not None
        assert converter.builder is not None

    def test_converter_with_config(self):
        """Test converter with custom config."""
        config = Config()
        config.conversion.dpi = 600
        converter = Converter(config=config)
        assert converter.config.conversion.dpi == 600

    def test_convert_nonexistent_file(self):
        """Test converting a non-existent file."""
        converter = Converter()
        with pytest.raises(FileNotFoundError):
            converter.convert("nonexistent.pdf")
