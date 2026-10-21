import base64
import io

import docx
import httpx
from pypdf import PdfReader

from Service.SettingsService import SettingsService


class DocumentParserUtility:
    """
    Utility for extracting readable text from various document formats
    (plain text, Markdown, PDF, Word documents, and images via Ollama vision OCR).

    Singleton per §8 CODING-RULES.md — use ``DocumentParserUtility.Current()``.
    """

    _current: "DocumentParserUtility | None" = None

    def __init__(self) -> None:
        if DocumentParserUtility._current is not None:
            raise RuntimeError(
                "DocumentParserUtility is a Singleton; use DocumentParserUtility.Current()."
            )

    @classmethod
    def Current(cls) -> "DocumentParserUtility":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    async def ParseDocumentAsynchronous(
        self,
        fileBytes: bytes,
        fileName: str,  # noqa: ARG002
        fileExtension: str,
    ) -> str:
        """
        Parse raw file bytes into extracted text based on the file extension.
        """
        cleanExt = fileExtension.lower().lstrip(".")

        if cleanExt in ("txt", "md", "markdown", "json", "csv", "xml", "html"):
            return self._ParsePlainText(fileBytes)
        elif cleanExt == "pdf":
            return self._ParsePdf(fileBytes)
        elif cleanExt in ("docx", "doc"):
            return self._ParseDocx(fileBytes)
        elif cleanExt in ("xlsx", "xls"):
            return self._ParseExcel(fileBytes)
        elif cleanExt in ("pptx", "ppt"):
            return self._ParsePowerPoint(fileBytes)
        elif cleanExt in ("png", "jpg", "jpeg", "webp", "bmp", "tiff"):
            return await self._ParseImageWithVisionAsynchronous(fileBytes)
        else:
            # Fallback to UTF-8 decoding
            return self._ParsePlainText(fileBytes)

    def _ParsePlainText(self, fileBytes: bytes) -> str:
        try:
            return fileBytes.decode("utf-8")
        except UnicodeDecodeError:
            return fileBytes.decode("latin-1", errors="replace")

    def _ParsePdf(self, fileBytes: bytes) -> str:
        reader = PdfReader(io.BytesIO(fileBytes))
        extractedPages: list[str] = []

        for pageIndex, page in enumerate(reader.pages):
            pageText = page.extract_text()
            if pageText and pageText.strip():
                extractedPages.append(f"[Page {pageIndex + 1}]\n{pageText.strip()}")

        return "\n\n".join(extractedPages)

    def _ParseDocx(self, fileBytes: bytes) -> str:
        document = docx.Document(io.BytesIO(fileBytes))
        paragraphs: list[str] = []

        for paragraph in document.paragraphs:
            if paragraph.text and paragraph.text.strip():
                paragraphs.append(paragraph.text.strip())

        for table in document.tables:
            for row in table.rows:
                rowCells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if rowCells:
                    paragraphs.append(" | ".join(rowCells))

        return "\n\n".join(paragraphs)

    def _ParseExcel(self, fileBytes: bytes) -> str:
        import openpyxl

        workbook = openpyxl.load_workbook(io.BytesIO(fileBytes), data_only=True)
        sheetsText: list[str] = []

        for sheetName in workbook.sheetnames:
            sheet = workbook[sheetName]
            rowStrings: list[str] = []
            for row in sheet.iter_rows(values_only=True):
                nonEmptyCells = [
                    str(cell).strip()
                    for cell in row
                    if cell is not None and str(cell).strip()
                ]
                if nonEmptyCells:
                    rowStrings.append(" | ".join(nonEmptyCells))
            if rowStrings:
                sheetsText.append(f"[Sheet: {sheetName}]\n" + "\n".join(rowStrings))

        return "\n\n".join(sheetsText)

    def _ParsePowerPoint(self, fileBytes: bytes) -> str:
        from pptx import Presentation

        presentation = Presentation(io.BytesIO(fileBytes))
        slidesText: list[str] = []

        for slideIndex, slide in enumerate(presentation.slides):
            slideLines: list[str] = []
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        text = paragraph.text.strip()
                        if text:
                            slideLines.append(text)
                elif shape.has_table:
                    for row in shape.table.rows:
                        rowCells = [
                            cell.text.strip() for cell in row.cells if cell.text.strip()
                        ]
                        if rowCells:
                            slideLines.append(" | ".join(rowCells))
            if slideLines:
                slidesText.append(f"[Slide {slideIndex + 1}]\n" + "\n".join(slideLines))

        return "\n\n".join(slidesText)

    async def _ParseImageWithVisionAsynchronous(self, fileBytes: bytes) -> str:
        settings = SettingsService.Current()
        base64Image = base64.b64encode(fileBytes).decode("utf-8")

        prompt = (
            "You are a specialized optical character recognition (OCR) "
            "and document extraction system. "
            "Extract all text, numbers, headings, tables, labels, and diagrams "
            "from this image accurately. "
            "Maintain document layout and structure. Output only the extracted content."
        )

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": "qwen2.5vl:7b",
                    "prompt": prompt,
                    "images": [base64Image],
                    "stream": False,
                },
            )

            if response.status_code == 200:
                result = response.json()
                return str(result.get("response", "")).strip()

            return f"[Image OCR failed: HTTP {response.status_code}]"
