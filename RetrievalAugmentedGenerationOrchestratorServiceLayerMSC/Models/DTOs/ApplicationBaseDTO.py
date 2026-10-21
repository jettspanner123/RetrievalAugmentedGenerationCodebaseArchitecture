from pydantic import BaseModel, ConfigDict


class ApplicationBaseDTO(BaseModel):
    """
    Base class for all Pydantic DTOs in the application.

    Ensures that PascalCase Python attributes are preserved as exact
    PascalCase JSON keys per §15 CODING-RULES.md.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
