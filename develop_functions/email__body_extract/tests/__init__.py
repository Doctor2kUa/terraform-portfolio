from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Extract Clean Email Body",
        description="Extract the clean body from a short email string with no LLM usage.",
        args_data={
            "email_body": "Hello, please review the document. Thank you!",
            "should_use_llm": False,
        },
        returns_data={
            "clean_email_body": "Hello, please review the document. Thank you!"
        },
    )
]
