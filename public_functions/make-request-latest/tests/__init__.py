from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Make HTTP POST Request with Complex Query Params and Headers",
        description="Make a POST request to a local endpoint, include multiple query parameters, data, and custom headers.",
        args_data={
            "url": "http://localhost:8000/webhook/path",
            "method": "post",
            "query_params": {"a": "a", "b": ["u", "sa"]},
            "data": {"var1": "value1", "var2": "value2"},
            "headers": {"head1": "val1", "head2": ["b", "n"]},
        },
        returns_data={
            # Example: a successful response from local webhook endpoint
        },
    )
]
