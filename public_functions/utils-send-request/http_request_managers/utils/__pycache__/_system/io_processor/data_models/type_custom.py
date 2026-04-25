from typing import Union

from _system.io_processor.data_models.schemas import (
    NextActionsByUIDSchema,
    NextActionsByUIDsFromContextSchema,
    NextActionsByKeysFromContextToUIDSSchema,
)

NextActionsType = Union[
    NextActionsByUIDSchema,
    NextActionsByUIDsFromContextSchema,
    NextActionsByKeysFromContextToUIDSSchema,
]
