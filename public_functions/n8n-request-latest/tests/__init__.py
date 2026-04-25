from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="POST request with query parameters, data, headers, file (n8n__request)",
        description="Check that the request is correctly formed with POST method, parameters, payload and file attachment.",
        args_data={
            "url": "http://localhost:8000/webhook/path",
            "method": "post",
            "query_params": {"a": "a", "b": ["u", "sa"]},
            "data": {"var1": "value1", "var2": "value2"},
            "headers": {"head1": "val1", "head2": ["b", "n"]},
            "files": [
                {
                    "base64_content": "c2FkYXNkYXM=",
                    "filename": "myfile.txt",
                    "media_type": "application/pasadf",
                }
            ],
        },
        returns_data={"status_code": 200},
    ),
]
