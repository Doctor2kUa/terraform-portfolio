from enum import StrEnum  # type: ignore[attr-defined]


class DataValuePathTypes(StrEnum):
    """
    Enum representing the types of paths to access data.

    Attributes:
        KEY: Represents accessing data by a key.
        INDEX: Represents accessing data by an index.
    """

    KEY = "KEY"
    INDEX = "INDEX"
    
    
class AppNames(StrEnum):
    EXECUTOR = "EXECUTOR"


class ContextTypes(StrEnum):
    """
    Enum representing the types of context.

    Attributes:
        PACKAGE: Represents a short context.
        SYSTEM: Represents a long context.
    """

    PACKAGE = "PACKAGE"
    SYSTEM = "SYSTEM"


class NextActionsDataType(StrEnum):
    UIDS = "UIDS"
    UIDS_FROM_CONTEXT = "UIDS_FROM_CONTEXT"
    KEYS_FROM_CONTEXT_TO_UIDS = "KEYS_FROM_CONTEXT_TO_UIDS"


class DBChangeType(StrEnum):
    UPDATE = "UPDATE"
    DELETE = "DELETE"


class ActionSystemKeys(StrEnum):
    ELSE = "$__ELSE__"
    ANY = "$__ANY__"
