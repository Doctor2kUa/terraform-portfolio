from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Write text content to PDF file",
        description="Converts text to a PDF file and returns base64 content.",
        args_data={
            "content": "Hello World",
            "file_name": "test.pdf",
            "text_type": "plain",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write dict as table to XLSX file",
        description="Converts a list of dicts to an XLSX file with plain text option.",
        args_data={
            "content": [{"col1": "Hello World"}],
            "file_name": "test.xlsx",
            "text_type": "plain",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write text to DOCX file",
        description="Creates a DOCX file with given plain text content.",
        args_data={
            "content": "Hello World",
            "file_name": "test.docx",
            "text_type": "plain",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write text to DOC file",
        description="Creates a DOC file with given plain text content.",
        args_data={
            "content": "Hello World",
            "file_name": "test.doc",
            "text_type": "plain",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write text to plain TXT file",
        description="Converts plain text to a TXT file and returns base64 result.",
        args_data={
            "content": "Hello World",
            "file_name": "test.txt",
            "text_type": "plain",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write text to PDF file with HTML type",
        description="Converts text to a PDF file using 'html' text type, returning base64.",
        args_data={
            "content": "Hello World",
            "file_name": "test.pdf",
            "text_type": "html",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Write text to DOCX file with HTML type",
        description="Converts HTML text to DOCX file and returns its base64 content.",
        args_data={
            "content": "Hello World",
            "file_name": "test.docx",
            "text_type": "html",
        },
        returns_data={},
    ),
]
