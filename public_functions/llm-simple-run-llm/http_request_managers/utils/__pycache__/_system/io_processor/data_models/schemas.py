from typing import Literal

from pydantic import BaseModel, model_validator

from _system.io_processor.data_models.common import PathDataByKeySchema, PathDataByIndexSchema
from _system.io_processor.data_models.enums import (
    NextActionsDataType,
    DataValuePathTypes,
)
from _system.io_processor.data_models.dynamic_schemas import (
    ContextPathDynamicDataSchema,
)


from typing import Literal, Union

from pydantic import BaseModel, Field


class NextActionsByUIDSchema(BaseModel):
    uids: list[str]
    type_: Literal[NextActionsDataType.UIDS] = (  # type: ignore[valid-type]
        NextActionsDataType.UIDS
    )


class NextActionsByUIDsFromContextSchema(BaseModel):
    context_path_data: ContextPathDynamicDataSchema
    type_: Literal[NextActionsDataType.UIDS_FROM_CONTEXT] = (  # type: ignore[valid-type]
        NextActionsDataType.UIDS_FROM_CONTEXT
    )


class NextActionsByKeysFromContextToUIDSSchema(BaseModel):
    context_path_data: ContextPathDynamicDataSchema
    uids_data: dict[str, list[str]]
    type_: Literal[NextActionsDataType.KEYS_FROM_CONTEXT_TO_UIDS] = (  # type: ignore[valid-type]
        NextActionsDataType.KEYS_FROM_CONTEXT_TO_UIDS
    )

    @model_validator(mode="before")
    @classmethod
    def normalize_uids_data(cls, values: dict):
        uids_data = values.get("uids_data", {})
        if isinstance(uids_data, dict):
            # Convert str → [str] for values that are strings — for backward compatibility with the old format
            values["uids_data"] = {
                k: [v] if isinstance(v, str) else v for k, v in uids_data.items()
            }
        return values


class GeneralMetaDataSchema(BaseModel):
    integration_uid: str | None = None
    package_uid: str | None = None
    trigger_uid: str | None = None
    instruction_uid: str | None = None
    project_key: str | None = None
    action_uid: str | None = None
    action_name: str | None = None
    function_uid: str | None = None
    function_name: str | None = None
    step_uid: str | None = None
    step_detail_uid: str | None = None


PathDataType = Union[PathDataByKeySchema, PathDataByIndexSchema]
