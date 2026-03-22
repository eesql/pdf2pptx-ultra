"""
PPTX building module using python-pptx.
"""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Emu, Inches, Pt

from pdf2pptx.parser import (
    PDFDocument,
    PageContent,
    TextBlock,
    ImageBlock,
    HyperlinkBlock,
)
from pdf2pptx.config import Config


@dataclass
class ConversionResult:
    """Result of a PDF to PPTX conversion."""
    success: bool
    output_path: str
    page_count: int
    text_count: int = 0
    image_count: int = 0
    table_count: int = 0
    hyperlink_count: int = 0
    warnings: list[str] = None
    report: str = ""
    
    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


class PPTXBuilder:
    """Build PowerPoint presentations from parsed PDF content."""

    def __init__(self, config: Config | None = None):
        self.config = config or Config()

    def build(self, pdf_doc: PDFDocument, output_path: str | Path) -> ConversionResult:
        """Build a PPTX file from a parsed PDF document."""
        output_path = Path(output_path)
        
        # Create presentation with same dimensions as first page
        prs = Presentation()
        
        if pdf_doc.pages:
            first_page = pdf_doc.pages[0]
            prs.slide_width = Emu(int(first_page.width * 914400 / 72))  # Points to EMU
            prs.slide_height = Emu(int(first_page.height * 914400 / 72))

        text_count = 0
        image_count = 0
        table_count = 0
        hyperlink_count = 0
        warnings = []

        # Process each page
        for page_content in pdf_doc.pages:
            slide = self._create_slide(prs, page_content)
            
            # Add background
            self._add_background(slide, page_content)
            
            # Add tables (before text to handle layout)
            for table_block in page_content.table_blocks:
                self._add_table(slide, table_block, page_content)
                table_count += 1
            
            # Add text blocks
            for text_block in page_content.text_blocks:
                self._add_text_box(slide, text_block, page_content)
                text_count += 1
            
            # Add images
            for image_block in page_content.image_blocks:
                self._add_image(slide, image_block, page_content)
                image_count += 1
            
            # Add hyperlinks
            for hyperlink in page_content.hyperlink_blocks:
                self._add_hyperlink(slide, hyperlink, page_content)
                hyperlink_count += 1

        # Save presentation
        output_path.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(output_path))

        # Generate report
        report = self._generate_report(
            pdf_doc, output_path, text_count, image_count, table_count, hyperlink_count, warnings
        )

        return ConversionResult(
            success=True,
            output_path=str(output_path),
            page_count=len(pdf_doc.pages),
            text_count=text_count,
            image_count=image_count,
            table_count=table_count,
            hyperlink_count=hyperlink_count,
            warnings=warnings,
            report=report,
        )

    def _create_slide(self, prs: Presentation, page_content: PageContent):
        """Create a new slide."""
        # Use blank layout
        blank_layout = prs.slide_layouts[6]  # Typically the blank layout
        return prs.slides.add_slide(blank_layout)

    def _add_background(self, slide, page_content: PageContent) -> None:
        """Add background to slide."""
        bg_type = page_content.background_type
        bg_data = page_content.background_data

        if bg_type == "solid" and bg_data:
            # Set solid background color
            if isinstance(bg_data, (tuple, list)) and len(bg_data) >= 3:
                # Ensure RGB values are integers 0-255
                r = int(max(0, min(255, bg_data[0])))
                g = int(max(0, min(255, bg_data[1])))
                b = int(max(0, min(255, bg_data[2])))
                slide.background.fill.solid()
                slide.background.fill.fore_color.rgb = RGBColor(r, g, b)
        elif bg_type == "image" and bg_data:
            # Set image background
            # TODO: Implement image background
            pass

    def _add_text_box(
        self, slide, text_block: TextBlock, page_content: PageContent
    ) -> None:
        """Add a text box to the slide."""
        # Convert PDF coordinates to PPT coordinates
        # PDF uses points, PPT uses EMUs (English Metric Units)
        left = Emu(int(text_block.bbox[0] * 914400 / 72))
        top = Emu(int(text_block.bbox[1] * 914400 / 72))
        width = Emu(int((text_block.bbox[2] - text_block.bbox[0]) * 914400 / 72))
        height = Emu(int((text_block.bbox[3] - text_block.bbox[1]) * 914400 / 72))

        # Create text box
        textbox = slide.shapes.add_textbox(left, top, width, height)
        tf = textbox.text_frame
        tf.word_wrap = True

        # Add paragraph with text
        p = tf.paragraphs[0]
        p.text = text_block.text

        # Set font properties
        if text_block.font_size:
            p.font.size = Pt(text_block.font_size)
        
        if text_block.font_name:
            # Apply font fallback chain
            font_name = self._resolve_font(text_block.font_name)
            p.font.name = font_name

        if text_block.font_color:
            r, g, b = text_block.font_color
            p.font.color.rgb = RGBColor(r, g, b)

    def _resolve_font(self, original_font: str) -> str:
        """Resolve font name with intelligent fallback chain."""
        if not original_font:
            return self.config.fonts.fallback_chain[0]
        
        # Common font mappings (PDF names -> Windows/Office names)
        font_mappings = {
            # Serif fonts
            "Times-Roman": "Times New Roman",
            "Times-Bold": "Times New Roman",
            "Times-Italic": "Times New Roman",
            "Times-BoldItalic": "Times New Roman",
            "TimesNewRoman": "Times New Roman",
            
            # Sans-serif fonts
            "Helvetica": "Arial",
            "Helvetica-Bold": "Arial",
            "Helvetica-Oblique": "Arial",
            "Helvetica-BoldOblique": "Arial",
            "Arial": "Arial",
            "ArialMT": "Arial",
            
            # Monospace fonts
            "Courier": "Courier New",
            "Courier-Bold": "Courier New",
            "Courier-Oblique": "Courier New",
            "Courier-BoldOblique": "Courier New",
            "CourierNew": "Courier New",
            
            # CJK fonts
            "SimSun": "SimSun",
            "宋体": "SimSun",
            "SimHei": "SimHei",
            "黑体": "SimHei",
            "MicrosoftYaHei": "Microsoft YaHei",
            "微软雅黑": "Microsoft YaHei",
            "PingFang-SC": "Microsoft YaHei",
            "PingFang-TC": "Microsoft YaHei",
        }
        
        # Check mappings first
        if original_font in font_mappings:
            return font_mappings[original_font]
        
        # Check if font name contains known keywords
        font_lower = original_font.lower()
        
        if "times" in font_lower or "serif" in font_lower:
            return "Times New Roman"
        if "helvetica" in font_lower or "arial" in font_lower:
            return "Arial"
        if "courier" in font_lower or "mono" in font_lower:
            return "Courier New"
        if "song" in font_lower or "宋" in original_font:
            return "SimSun"
        if "hei" in font_lower or "黑" in original_font:
            return "SimHei"
        if "yahei" in font_lower or "雅黑" in original_font:
            return "Microsoft YaHei"
        
        # Use fallback chain
        for font in self.config.fonts.fallback_chain:
            return font
        
        return original_font

    def _add_image(
        self, slide, image_block: ImageBlock, page_content: PageContent
    ) -> None:
        """Add an image to the slide."""
        if not image_block.image_data:
            return

        # Use page dimensions if bbox not set
        if image_block.bbox == (0, 0, 0, 0):
            # Default position - will need refinement
            left = Inches(0)
            top = Inches(0)
            width = None
            height = None
        else:
            left = Emu(int(image_block.bbox[0] * 914400 / 72))
            top = Emu(int(image_block.bbox[1] * 914400 / 72))
            width = Emu(int((image_block.bbox[2] - image_block.bbox[0]) * 914400 / 72))
            height = Emu(int((image_block.bbox[3] - image_block.bbox[1]) * 914400 / 72))

        try:
            image_stream = BytesIO(image_block.image_data)
            slide.shapes.add_picture(
                image_stream, left, top, width=width, height=height
            )
        except Exception as e:
            # Log warning but continue
            pass

    def _add_table(
        self, slide, table_block: "TableBlock", page_content: PageContent
    ) -> None:
        """Add a table to the slide."""
        from pdf2pptx.parser import TableBlock
        
        if not table_block.rows:
            return
        
        rows = len(table_block.rows)
        cols = max(len(row) for row in table_block.rows) if table_block.rows else 0
        
        if rows == 0 or cols == 0:
            return

        # Convert PDF coordinates to PPT coordinates
        left = Emu(int(table_block.bbox[0] * 914400 / 72))
        top = Emu(int(table_block.bbox[1] * 914400 / 72))
        width = Emu(int((table_block.bbox[2] - table_block.bbox[0]) * 914400 / 72))
        height = Emu(int((table_block.bbox[3] - table_block.bbox[1]) * 914400 / 72))

        try:
            # Create table shape
            table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
            table = table_shape.table
            
            # Fill in table data
            for row_idx, row_data in enumerate(table_block.rows):
                for col_idx, cell_text in enumerate(row_data):
                    if col_idx < cols and row_idx < rows:
                        cell = table.cell(row_idx, col_idx)
                        cell.text = str(cell_text) if cell_text else ""
        except Exception:
            # If table creation fails, skip this table
            pass

    def _add_hyperlink(
        self, slide, hyperlink: HyperlinkBlock, page_content: PageContent
    ) -> None:
        """Add a hyperlink to the slide by finding overlapping text shapes."""
        if not hyperlink.url:
            return
        
        # Find text shapes that overlap with hyperlink bbox
        # This is a simplified approach - finds first match
        hbbox = hyperlink.bbox
        
        for shape in slide.shapes:
            if not hasattr(shape, "text_frame"):
                continue
            
            # Check if shape overlaps with hyperlink area
            shape_bbox = (
                shape.left / 914400 * 72,  # EMU to points
                shape.top / 914400 * 72,
                (shape.left + shape.width) / 914400 * 72,
                (shape.top + shape.height) / 914400 * 72,
            )
            
            # Simple overlap check
            if (hbbox[0] <= shape_bbox[2] and hbbox[2] >= shape_bbox[0] and
                hbbox[1] <= shape_bbox[3] and hbbox[3] >= shape_bbox[1]):
                
                # Found overlapping shape - add hyperlink to text
                try:
                    for paragraph in shape.text_frame.paragraphs:
                        for run in paragraph.runs:
                            run.hyperlink.address = hyperlink.url
                            break
                except Exception:
                    pass
                break

    def _generate_report(
        self,
        pdf_doc: PDFDocument,
        output_path: Path,
        text_count: int,
        image_count: int,
        table_count: int,
        hyperlink_count: int,
        warnings: list[str],
    ) -> str:
        """Generate a conversion report."""
        report_lines = [
            f"# 转换报告",
            f"",
            f"## 概览",
            f"- 输入: {pdf_doc.file_path} ({pdf_doc.page_count} 页)",
            f"- 输出: {output_path} ({pdf_doc.page_count} 页)",
            f"",
            f"## 元素统计",
            f"- 文本框: {text_count} 个",
            f"- 表格: {table_count} 个",
            f"- 图片: {image_count} 张",
            f"- 超链接: {hyperlink_count} 个",
        ]
        
        if warnings:
            report_lines.extend([
                f"",
                f"## 警告",
            ])
            for warning in warnings:
                report_lines.append(f"- {warning}")
        
        return "\n".join(report_lines)
