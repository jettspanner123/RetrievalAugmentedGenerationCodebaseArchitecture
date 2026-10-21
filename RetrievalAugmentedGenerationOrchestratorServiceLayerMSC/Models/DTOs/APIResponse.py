from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

ResponseDataType = TypeVar("ResponseDataType")


class APIResponse(BaseModel, Generic[ResponseDataType]):
    """
    Standard API response envelope for all endpoints.

    Always use this exact name — never ``ApiResponse`` or any variant.
    All standard API endpoints must return ``APIResponse[T]``.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )

    Status: bool
    Message: str
    Data: ResponseDataType | None = None
    Errors: list[str] = []

    @classmethod
    def Succeeded(
        cls,
        data: ResponseDataType,
        message: str,
        statusCode: int,  # noqa: ARG003
    ) -> "APIResponse[ResponseDataType]":
        return cls(Status=True, Message=message, Data=data, Errors=[])

    @classmethod
    def Failed(
        cls,
        message: str,
        errors: list[str],
        statusCode: int,  # noqa: ARG003
    ) -> "APIResponse[ResponseDataType]":
        return cls(Status=False, Message=message, Data=None, Errors=errors)
