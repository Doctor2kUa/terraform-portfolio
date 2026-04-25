import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Mongo Delete",
        description="Delete document from a collection.",
        args_data={
            "connection_string": os.environ.get(
                "MONGODB_CONNECTION_STRING", "<MONGODB_CONNECTION_STRING>"
            ),
            "database": "core-dblocalhost",
            "collection": "chat_message_bot_511cd7dc-2ff3-4e42-b1e6-4257882a8af9",
            "filter": {"0": True},
        },
        returns_data={
            "deleted_count": 1,
        },
    )
]
