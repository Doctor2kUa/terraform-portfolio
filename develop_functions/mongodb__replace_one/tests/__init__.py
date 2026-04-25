import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Mongo Replace One",
        description="Replace one document in a collection.",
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
            "modified_count": 1,
            "upserted_id": "7fffffff0000000000000040",
        },
    )
]
