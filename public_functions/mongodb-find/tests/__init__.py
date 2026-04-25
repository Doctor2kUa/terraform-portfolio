import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Mongo Find",
        description="Find document from a collection.",
        args_data={
            "connection_string": os.environ.get(
                "MONGODB_CONNECTION_STRING", "<MONGODB_CONNECTION_STRING>"
            ),
            "database": "core-dblocalhost",
            "collection": "chat_message_bot_511cd7dc-2ff3-4e42-b1e6-4257882a8af9",
            "filter": {"type": "AI"},
            "skip": -100,
            "limit": 1,
            "sort": {"updated_at": -1},
            "projection": {
                "content": True,
                "for_reply.in_reply_to_message_id": True,
                "_id": False,
            },
        },
        returns_data={
            "result": [],
        },
    )
]
