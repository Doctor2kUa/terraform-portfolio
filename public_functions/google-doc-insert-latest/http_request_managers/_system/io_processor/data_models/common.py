from typing import Literal

from _system.io_processor.data_models.enums import DataValuePathTypes
from pydantic import BaseModel, Field


class PathDataByKeySchema(BaseModel):
    """
    Schema representing a path to access data by a key.

    Attributes:
        type_: The type of path, which must be `KEY`.
        key: The key used to access the data.
    """

    type_: Literal[DataValuePathTypes.KEY] = Field(DataValuePathTypes.KEY)  # type: ignore[valid-type]
    key: str


class PathDataByIndexSchema(BaseModel):
    """
    Schema representing a path to access data by an index.

    Attributes:
        type_: The type of path, which must be `INDEX`.
        index: The index used to access the data.
    """

    type_: Literal[DataValuePathTypes.INDEX] = Field(  # type: ignore[valid-type]
        DataValuePathTypes.INDEX
    )
    index: int
