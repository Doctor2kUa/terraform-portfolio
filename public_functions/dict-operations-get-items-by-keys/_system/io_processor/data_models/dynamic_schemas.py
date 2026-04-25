from __future__ import annotations

from typing import Literal, Union

from pydantic import BaseModel, Field

from _system.io_processor.data_models.enums import ContextTypes
from _system.io_processor.data_models.enums import DataValuePathTypes
from _system.io_processor.data_models.common import PathDataByIndexSchema


class PathDataByKeyDynamicSchema(BaseModel):
    """
    Schema representing a path to access data by a key.

    Attributes:
        type_: The type of path, which must be `KEY`.
        key: The key used to access the data.
    """

    type_: Literal[DataValuePathTypes.KEY] = Field(DataValuePathTypes.KEY)  # type: ignore[valid-type]
    key: str | ContextPathDynamicDataSchema


PathDynamicDataType = Union[PathDataByKeyDynamicSchema, PathDataByIndexSchema]


class ContextPathDynamicDataSchema(BaseModel):
    """
    Schema representing a data value, including its context and access path.

    Attributes:
        context_type: The type of context (e.g., PACKAGE or SYSTEM).
        path_data: A list of paths (by key or index) to access the data.
    """

    context_type: ContextTypes
    path_data: list[PathDynamicDataType]
