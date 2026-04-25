from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="File Type Detection",
        description="Detect the file type (image, audio, video, document) based on standard file extensions or return None for unknown.",
        args_data={"file_name": "file_test.jpg"},
        returns_data={"file_type": "image"},
    ),
    # repeat for each extension/type as per the test file...
]
