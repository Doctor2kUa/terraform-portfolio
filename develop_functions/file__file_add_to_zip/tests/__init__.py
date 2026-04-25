from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Add File to ZIP Archive",
        description="Add a text file (base64) to a ZIP archive and check that an archive file is produced.",
        args_data={
            "files_base64": [
                {"file_base64": "aGVsbG8=", "file_name": "hello.txt"},
            ]
        },
        returns_data={
            # 'archive' field must contain a non-empty archive
        },
    )
]
