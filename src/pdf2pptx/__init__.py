"""
PDF2PPTX-Ultra: Convert AI-generated PDF reports to editable PowerPoint files.

Features:
- Preserve original backgrounds
- Keep all component styles
- Ensure all text is editable
- Support tables, images, hyperlinks
- Optional AI chart recognition
"""

from pdf2pptx.config import Config
from pdf2pptx.converter import Converter

__version__ = "0.1.0"
__author__ = "pdf2pptx-ultra team"
__all__ = ["Converter", "Config"]
