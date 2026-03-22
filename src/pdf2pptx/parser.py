"""
PDF parsing module using PyMuPDF.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF


@dataclass
class TextBlock:
    """Represents a text block extracted from PDF."""
    text: str
    bbox: tuple[float, float, float, float]  # x0, y0, x1, y1
    font_name: str = ""
    font_size: float = 12.0
    font_color: tuple[int, int, int] = (0, 0, 0)
    page_num: int = 0


@dataclass
class ImageBlock:
    """Represents an image extracted from PDF."""
    image_data: bytes
    bbox: tuple[float, float, float, float]
    page_num: int = 0
    image_format: str = ""


@dataclass
class TableBlock:
    """Represents a table extracted from PDF."""
    rows: list[list[str]]
    bbox: tuple[float, float, float, float]
    page_num: int = 0


@dataclass
class HyperlinkBlock:
    """Represents a hyperlink extracted from PDF."""
    text: str
    url: str
    bbox: tuple[float, float, float, float]
    page_num: int = 0


@dataclass
class PageContent:
    """Represents all content from a single PDF page."""
    page_num: int
    width: float
    height: float
    text_blocks: list[TextBlock] = field(default_factory=list)
    image_blocks: list[ImageBlock] = field(default_factory=list)
    table_blocks: list[TableBlock] = field(default_factory=list)
    hyperlink_blocks: list[HyperlinkBlock] = field(default_factory=list)
    background_type: str = "none"  # none, solid, gradient, image
    background_data: Any = None


@dataclass
class PDFDocument:
    """Represents a parsed PDF document."""
    file_path: str
    pages: list[PageContent] = field(default_factory=list)
    page_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


class PDFParser:
    """Parse PDF files and extract content for PPT conversion."""

    def __init__(self, dpi: int = 300):
        self.dpi = dpi

    def parse(self, pdf_path: str | Path) -> PDFDocument:
        """Parse a PDF file and return structured content."""
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        doc = fitz.open(str(pdf_path))

        pdf_doc = PDFDocument(
            file_path=str(pdf_path),
            page_count=doc.page_count,
            metadata=doc.metadata or {},
        )

        for page_num in range(doc.page_count):
            page = doc[page_num]
            page_content = self._parse_page(page, page_num)
            pdf_doc.pages.append(page_content)

        doc.close()
        return pdf_doc

    def _parse_page(self, page: fitz.Page, page_num: int, use_ocr: bool = True) -> PageContent:
        """Parse a single PDF page."""
        page_content = PageContent(
            page_num=page_num,
            width=page.rect.width,
            height=page.rect.height,
        )

        # Check if this is an image-based page (scanned PDF)
        is_image_page = self._is_image_page(page)
        
        if is_image_page and use_ocr:
            # Try OCR for scanned pages
            text_blocks, warnings = self._ocr_page(page, page_num)
            page_content.text_blocks = text_blocks
            # Keep the page image as background
            page_content.image_blocks = self._extract_images(page, page_num)
        else:
            # Normal text-based PDF
            # Extract tables first (to exclude table text from text extraction)
            page_content.table_blocks = self._extract_tables(page, page_num)

            # Extract text blocks with formatting
            page_content.text_blocks = self._extract_text(page, page_num)

            # Extract images
            page_content.image_blocks = self._extract_images(page, page_num)

            # Extract hyperlinks
            page_content.hyperlink_blocks = self._extract_hyperlinks(page, page_num)

            # Extract background
            page_content.background_type, page_content.background_data = \
                self._extract_background(page)

        return page_content

    def _extract_text(self, page: fitz.Page, page_num: int) -> list[TextBlock]:
        """Extract text blocks with font information."""
        blocks = []

        # Use get_text with dict format for detailed info
        text_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)

        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:  # Skip non-text blocks
                continue

            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "").strip()
                    if not text:
                        continue

                    # Extract color (RGB)
                    color = span.get("color", 0)
                    r = (color >> 16) & 0xFF
                    g = (color >> 8) & 0xFF
                    b = color & 0xFF

                    blocks.append(TextBlock(
                        text=text,
                        bbox=(
                            span["bbox"][0],
                            span["bbox"][1],
                            span["bbox"][2],
                            span["bbox"][3],
                        ),
                        font_name=span.get("font", ""),
                        font_size=span.get("size", 12.0),
                        font_color=(r, g, b),
                        page_num=page_num,
                    ))

        return blocks

    def _extract_images(self, page: fitz.Page, page_num: int) -> list[ImageBlock]:
        """Extract images from the page."""
        blocks = []

        image_list = page.get_images(full=True)

        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]

            try:
                base_image = page.parent.extract_image(xref)
                if base_image:
                    blocks.append(ImageBlock(
                        image_data=base_image["image"],
                        bbox=(0, 0, 0, 0),  # Will be refined later
                        page_num=page_num,
                        image_format=base_image.get("ext", ""),
                    ))
            except Exception:
                pass

        return blocks

    def _extract_tables(self, page: fitz.Page, page_num: int) -> list[TableBlock]:
        """Extract tables from the page using PyMuPDF's find_tables."""
        blocks = []

        try:
            # PyMuPDF 1.23+ has find_tables method
            tables = page.find_tables()

            for table in tables:
                # Extract table content
                extracted = table.extract()
                if extracted:
                    blocks.append(TableBlock(
                        rows=extracted,
                        bbox=(
                            table.bbox[0],
                            table.bbox[1],
                            table.bbox[2],
                            table.bbox[3],
                        ),
                        page_num=page_num,
                    ))
        except Exception:
            # find_tables may not be available in older versions
            pass

        return blocks

    def _extract_hyperlinks(
        self, page: fitz.Page, page_num: int
    ) -> list[HyperlinkBlock]:
        """Extract hyperlinks from the page."""
        blocks = []

        link_list = page.get_links()

        for link in link_list:
            if link.get("kind") != fitz.LINK_URI:
                continue

            uri = link.get("uri", "")
            if not uri:
                continue

            # Get link area
            rect = link.get("from", fitz.Rect())

            blocks.append(HyperlinkBlock(
                text="",  # Will be filled by text extraction
                url=uri,
                bbox=(rect.x0, rect.y0, rect.x1, rect.y1),
                page_num=page_num,
            ))

        return blocks

    def _extract_background(
        self, page: fitz.Page
    ) -> tuple[str, Any]:
        """Extract page background type and data."""
        # Check for solid background
        drawings = page.get_drawings()

        if not drawings:
            return ("none", None)

        # Simple heuristic: check first large rectangle
        for d in drawings:
            if d.get("rect") and d.get("fill"):
                rect = d["rect"]
                fill = d["fill"]

                # Check if it covers most of the page
                if (rect.width >= page.rect.width * 0.9 and
                    rect.height >= page.rect.height * 0.9):
                    return ("solid", fill)

        return ("none", None)

    def render_page_as_image(
        self, page: fitz.Page, dpi: int | None = None
    ) -> bytes:
        """Render a page as an image for background extraction."""
        dpi = dpi or self.dpi
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        return pix.tobytes("png")

    def _is_image_page(self, page: fitz.Page) -> bool:
        """Check if a page is an image-based page (scanned PDF)."""
        text = page.get_text().strip()
        images = page.get_images()
        
        # If no text but has large image, it's likely a scanned page
        return len(text) == 0 and len(images) > 0

    def _ocr_page(
        self,
        page: fitz.Page,
        page_num: int,
        dpi: int = 300,
        min_confidence: int = 60,
        languages: list[str] | None = None,
        preprocess: bool = True,
    ) -> tuple[list[TextBlock], list[str]]:
        """
        Perform OCR on an image-based page with enhanced quality.

        Args:
            page: PDF page object
            page_num: Page number
            dpi: Resolution for rendering (default 300, higher = better quality)
            min_confidence: Minimum confidence threshold (0-100)
            languages: List of language codes for OCR (e.g., ['eng', 'chi_sim'])
            preprocess: Whether to apply image preprocessing

        Returns:
            Tuple of (text blocks, warnings)
        """
        blocks = []
        warnings = []

        try:
            import pytesseract
            from PIL import Image, ImageEnhance, ImageFilter
            import io

            # Render page to image at high DPI
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes("png")

            # Open with PIL
            img = Image.open(io.BytesIO(img_data))

            # Apply preprocessing for better OCR quality
            if preprocess:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                # Enhance contrast
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(1.3)

                # Sharpen the image
                img = img.filter(ImageFilter.SHARPEN)

            # Determine language settings
            if languages is None:
                lang = 'eng'
            else:
                lang = '+'.join(languages)

            # OCR configuration
            # --oem 3: Use LSTM OCR engine
            # --psm 6: Assume uniform block of text
            ocr_config = r'--oem 3 --psm 6'

            # Perform OCR with confidence data
            data = pytesseract.image_to_data(
                img,
                lang=lang,
                config=ocr_config,
                output_type=pytesseract.Output.DICT
            )

            # Extract text blocks with positions and confidence filtering
            n_boxes = len(data['text'])
            low_confidence_count = 0

            for i in range(n_boxes):
                text = data['text'][i].strip()
                if not text:
                    continue

                # Get confidence
                conf = int(data['conf'][i]) if data['conf'][i] != '-1' else 0

                # Filter low confidence results
                if conf < min_confidence:
                    low_confidence_count += 1
                    warnings.append(
                        f"Page {page_num + 1}: Low confidence ({conf}%) for '{text[:30]}...'"
                    )
                    continue

                # Convert pixel coordinates to PDF points
                x = data['left'][i] / dpi * 72
                y = data['top'][i] / dpi * 72
                w = data['width'][i] / dpi * 72
                h = data['height'][i] / dpi * 72

                # Skip invalid bounding boxes
                if w <= 0 or h <= 0:
                    continue

                # Get font size from height
                font_size = max(1, min(4000, h * 0.8))

                blocks.append(TextBlock(
                    text=text,
                    bbox=(x, y, x + w, y + h),
                    font_name="Arial",  # Default font for OCR
                    font_size=font_size,
                    font_color=(0, 0, 0),
                    page_num=page_num,
                ))

            if low_confidence_count > 0:
                warnings.insert(0,
                    f"Page {page_num + 1}: {low_confidence_count} low confidence results filtered"
                )

        except ImportError:
            warnings.append("OCR dependencies not installed. Install pytesseract.")
        except Exception as e:
            warnings.append(f"OCR failed on page {page_num + 1}: {str(e)}")

        return blocks, warnings
