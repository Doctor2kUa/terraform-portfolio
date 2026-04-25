import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Mongo Update",
        description="Update document in a collection.",
        args_data={
            "connection_string": os.environ.get(
                "MONGODB_CONNECTION_STRING", "<MONGODB_CONNECTION_STRING>"
            ),
            "database": "core-dblocalhost",
            "collection": "chat_message_bot_511cd7dc-2ff3-4e42-b1e6-4257882a8af9",
            "filter": {"0": "OOO"},
            "update": {"$set": {"opwq": "7fffffff0000000000000040"}},
            "upsert": True,
        },
        returns_data={
            "matched_count": 1,
        },
    )
]
