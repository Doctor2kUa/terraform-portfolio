from typing import Union

from _system.io_processor.data_models.schemas import (
    NextActionsByKeysFromContextToUIDSSchema,
    NextActionsByUIDSchema,
    NextActionsByUIDsFromContextSchema,
)

NextActionsType = Union[
    NextActionsByUIDSchema,
    NextActionsByUIDsFromContextSchema,
    NextActionsByKeysFromContextToUIDSSchema,
]
