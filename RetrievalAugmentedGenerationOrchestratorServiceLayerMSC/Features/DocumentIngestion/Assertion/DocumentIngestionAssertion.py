import os

from fastapi import UploadFile

from Exceptions.ValidationException import ValidationException
from Features.DocumentIngestion.Models.DocumentUploadRequestDTO import DocumentUploadRequestDTO


class DocumentIngestionAssertion:
    """
    Assertion guard for the DocumentIngestion feature.

    Validates DocumentUploadRequestDTO and UploadFile contracts before service execution.
    Mirrors §10 CODING-RULES.md — use ``DocumentIngestionAssertion.Current()``.
    """

    _current: "DocumentIngestionAssertion | None" = None
    _MAX_FILE_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB
    _ALLOWED_EXTENSIONS: set[str] = {
        ".txt",
        ".md",
        ".markdown",
        ".pdf",
        ".docx",
        ".doc",
        ".xlsx",
        ".xls",
        ".pptx",
        ".ppt",
        ".csv",
        ".json",
        ".xml",
        ".html",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".bmp",
        ".tiff",
    }

    def __init__(self) -> None:
        if DocumentIngestionAssertion._current is not None:
            raise RuntimeError(
                "DocumentIngestionAssertion is a Singleton; "
                "use DocumentIngestionAssertion.Current()."
            )

    @classmethod
    def Current(cls) -> "DocumentIngestionAssertion":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    def AssertUploadFile(self, file: UploadFile | None) -> None:
        """
        Assert that an uploaded file is present, has a valid file name,
        an allowed extension, and does not exceed size limits.

        Raises ``ValidationException`` if validation fails per §10 CODING-RULES.md.
        """
        if file is None or not file.filename:
            raise ValidationException(["A valid file must be uploaded via multipart form-data."])

        trimmedFileName = file.filename.strip()
        if not trimmedFileName:
            raise ValidationException(["Uploaded file must have a non-empty file name."])

        _, extension = os.path.splitext(trimmedFileName.lower())
        if not extension or extension not in self._ALLOWED_EXTENSIONS:
            allowedList = ", ".join(sorted(self._ALLOWED_EXTENSIONS))
            raise ValidationException(
                [f"Unsupported file format '{extension}'. Allowed formats: {allowedList}."]
            )

        if file.size is not None and file.size > self._MAX_FILE_SIZE_BYTES:
            maxMb = self._MAX_FILE_SIZE_BYTES // (1024 * 1024)
            raise ValidationException(
                [f"File size ({file.size} bytes) exceeds maximum allowed limit of {maxMb}MB."]
            )

    def AssertAtLeastOneFile(self, files: list[UploadFile] | None) -> None:
        """
        Assert that a batch upload request includes at least one file.

        Raises ``ValidationException`` if validation fails per §10 CODING-RULES.md.
        """
        if not files:
            raise ValidationException(
                ["At least one file must be uploaded via multipart form-data."]
            )

    def AssertFileBytes(self, fileBytes: bytes) -> None:
        """
        Assert that read file bytes are non-empty and within allowable size limits.
        """
        if not fileBytes:
            raise ValidationException(["Uploaded file content is empty."])

        if len(fileBytes) > self._MAX_FILE_SIZE_BYTES:
            maxMb = self._MAX_FILE_SIZE_BYTES // (1024 * 1024)
            raise ValidationException(
                [f"File size ({len(fileBytes)} bytes) exceeds maximum allowed limit of {maxMb}MB."]
            )

    def AssertUploadRequest(self, request: DocumentUploadRequestDTO | None) -> None:
        """
        Assert that the upload request is non-null, has a valid file name,
        an allowed extension, and does not exceed file size limits.

        Raises ``ValidationException`` if validation fails per §10 CODING-RULES.md.
        """
        if request is None:
            raise ValidationException("Document upload request body cannot be empty.")

        if not request.FileName or not request.FileName.strip():
            raise ValidationException(["A file name must be provided."])

        if not request.FileContentBase64 or not request.FileContentBase64.strip():
            raise ValidationException(["File content cannot be empty."])

        _, extension = os.path.splitext(request.FileName.lower())
        if extension not in self._ALLOWED_EXTENSIONS:
            allowedList = ", ".join(sorted(self._ALLOWED_EXTENSIONS))
            raise ValidationException(
                [f"Unsupported file format '{extension}'. Allowed formats: {allowedList}."]
            )

        # Approximate byte size from base64 length: (len * 3) / 4
        estimatedBytes = (len(request.FileContentBase64) * 3) // 4
        if estimatedBytes > self._MAX_FILE_SIZE_BYTES:
            maxMb = self._MAX_FILE_SIZE_BYTES // (1024 * 1024)
            raise ValidationException(
                [f"Estimated file size exceeds maximum allowed limit of {maxMb}MB."]
            )
