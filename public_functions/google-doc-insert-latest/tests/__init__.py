import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get content from google doc",
        description="Get content from google doc",
        args_data={
            "doc_url_or_id": os.environ.get("GOOGLE_DOC_URL", "<GOOGLE_DOC_ID or URL>"),
            "text": "test text",
            "google_access_token": os.environ.get(
                "GOOGLE_ACCESS_TOKEN", "<GOOGLE_ACCESS_KEY>"
            ),
        },
        returns_data={
            "was_edited": True,
        },
    )
]
