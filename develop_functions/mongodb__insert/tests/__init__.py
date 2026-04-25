import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Mongo Insert",
        description="Insert document in a collection.",
        args_data={
            "connection_string": os.environ.get(
                "MONGODB_CONNECTION_STRING", "<MONGODB_CONNECTION_STRING>"
            ),
            "database": "core-dblocalhost",
            "collection": "chat_message_bot_511cd7dc-2ff3-4e42-b1e6-4257882a8af9",
            "document": {
                "a": {"b": ["asd", 123, 3.023, True]},
                "0": True,
                "g": "ObjectId(688bb32e737dbe4a61c8363b)",
            },
        },
        returns_data={
            "inserted_id": "12312-12312-12312-12312",
        },
    )
]
