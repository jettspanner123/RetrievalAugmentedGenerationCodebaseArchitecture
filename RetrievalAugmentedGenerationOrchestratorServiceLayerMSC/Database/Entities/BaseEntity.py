from sqlalchemy.orm import DeclarativeBase


class BaseEntity(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM entities in the application.

    Every persistence entity must inherit from this class and explicitly define
    its table name via ``__tablename__ = "RK_{Name}TBL"`` per §19 CODING-RULES.md.
    """

    pass
