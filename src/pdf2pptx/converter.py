"""
Core converter module that orchestrates PDF to PPTX conversion.
"""

from pathlib import Path
from typing import Iterator

from pdf2pptx.config import Config
from pdf2pptx.parser import PDFParser
from pdf2pptx.builder import PPTXBuilder, ConversionResult


class Converter:
    """Main converter class for PDF to PPTX conversion."""

    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self.parser = PDFParser(dpi=self.config.conversion.dpi)
        self.builder = PPTXBuilder(config=self.config)

    def convert(
        self,
        pdf_path: str | Path,
        output_path: str | Path | None = None,
    ) -> ConversionResult:
        """
        Convert a PDF file to PPTX.
        
        Args:
            pdf_path: Path to input PDF file
            output_path: Path to output PPTX file (optional, defaults to same name with .pptx)
            
        Returns:
            ConversionResult with details about the conversion
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        if output_path is None:
            output_path = pdf_path.with_suffix(".pptx")
        else:
            output_path = Path(output_path)

        # Parse PDF
        pdf_doc = self.parser.parse(pdf_path)
        
        # Build PPTX
        result = self.builder.build(pdf_doc, output_path)
        
        return result

    def convert_batch(
        self,
        pdf_files: list[str | Path],
        output_dir: str | Path,
    ) -> list[ConversionResult]:
        """
        Convert multiple PDF files to PPTX.
        
        Args:
            pdf_files: List of PDF file paths
            output_dir: Directory for output PPTX files
            
        Returns:
            List of ConversionResult objects
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = []
        for pdf_file in pdf_files:
            pdf_path = Path(pdf_file)
            output_path = output_dir / pdf_path.with_suffix(".pptx").name
            
            try:
                result = self.convert(pdf_path, output_path)
            except Exception as e:
                result = ConversionResult(
                    success=False,
                    output_path=str(output_path),
                    page_count=0,
                    warnings=[str(e)],
                )
            
            results.append(result)
        
        return results

    def convert_iter(
        self,
        pdf_files: list[str | Path],
        output_dir: str | Path,
    ) -> Iterator[ConversionResult]:
        """
        Convert multiple PDF files with progress yield.
        
        Yields ConversionResult after each file.
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for pdf_file in pdf_files:
            pdf_path = Path(pdf_file)
            output_path = output_dir / pdf_path.with_suffix(".pptx").name
            
            try:
                result = self.convert(pdf_path, output_path)
            except Exception as e:
                result = ConversionResult(
                    success=False,
                    output_path=str(output_path),
                    page_count=0,
                    warnings=[str(e)],
                )
            
            yield result
