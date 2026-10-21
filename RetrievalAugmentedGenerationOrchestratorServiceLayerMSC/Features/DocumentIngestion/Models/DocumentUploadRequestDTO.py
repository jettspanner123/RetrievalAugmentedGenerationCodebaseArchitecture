import base64

from pydantic import Field, field_validator

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class DocumentUploadRequestDTO(ApplicationBaseDTO):
    """
    Request DTO for uploading and indexing a document in the knowledge base.

    Inherits from ApplicationBaseDTO for PascalCase JSON serialization (§2, §15).
    """

    FileName: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="The original name of the document file including its extension.",
    )
    FileContentBase64: str = Field(
        ...,
        min_length=1,
        description="The Base64-encoded binary content of the file.",
    )
    MimeType: str | None = Field(
        default=None,
        max_length=100,
        description="Optional MIME type of the document.",
    )

    @field_validator("FileName")
    @classmethod
    def ValidateFileName(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("FileName cannot be empty or whitespace.")
        if "." not in trimmed:
            raise ValueError("FileName must include a valid file extension (e.g. .pdf, .md).")
        return trimmed

    @field_validator("FileContentBase64")
    @classmethod
    def ValidateBase64Content(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("FileContentBase64 cannot be empty.")
        try:
            # Validate that the string is decodable base64
            base64.b64decode(trimmed, validate=True)
        except Exception as ex:
            raise ValueError(f"FileContentBase64 is not valid Base64 data: {ex}") from ex
        return trimmed
