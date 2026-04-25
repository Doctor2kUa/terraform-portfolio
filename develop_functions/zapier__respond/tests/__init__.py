from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Respond to Zapier integration request",
        description="Responds with provided headers and nested data returned from the Zapier webhook endpoint.",
        args_data={
            "integration_url": "http://localhost:8000",
            "request_id": "a6da9483-5cd0-43a7-8703-4wddsf753c295075d",
            "response_headers": {
                "head1": "val1",
                "head2": ["val2", "val3"],
                "Content-Type": "as",
            },
            "data": {"a": {"b": [1, 2, 3]}, "n": 102},
            # "file" is optional
        },
        returns_data={},
    )
]
