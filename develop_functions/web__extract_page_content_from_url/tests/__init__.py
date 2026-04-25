from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Extract and clean page content from URL",
        description="Fetches content from a supplied page URL and returns its textual content, removing any HTML tags if requested.",
        args_data={"page_url": "http://example.com", "should_clear_html": True},
        returns_data={"page_content": "<any string>"},
    )
]
