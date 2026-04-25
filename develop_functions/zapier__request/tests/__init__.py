from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Send POST request to zapier endpoint with query params, data, headers",
        description="Sends POST request to Zapier endpoint with parameters and checks that the content is properly passed.",
        args_data={
            "url": "http://localhost:8000/webhook/path",
            "method": "post",
            "query_params": {"a": "a", "b": ["u", "sa"]},
            "data": {"var1": "value1", "var2": "value2"},
            "headers": {"head1": "val1", "head2": ["b", "n"]},
        },
        returns_data={},
    )
]
