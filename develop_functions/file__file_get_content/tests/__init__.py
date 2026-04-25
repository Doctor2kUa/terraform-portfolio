from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Extract text from PDF file base64",
        description="Decodes a sample PDF from base64 and checks for proper content extraction.",
        args_data={"file_name": "sample.pdf", "file_base64": "<base64 content>"},
        returns_data={"text": "hello world!"},
    ),
    FunctionTestCasesDataSchema(
        title="Extract text from DOCX file base64",
        description="Decodes a sample DOCX from base64 and checks if the text 'hello world!' is extracted.",
        args_data={"file_name": "sample.docx", "file_base64": "<base64 content>"},
        returns_data={"text": "hello world!"},
    ),
    FunctionTestCasesDataSchema(
        title="Extract text from Markdown file base64",
        description="Decodes a sample Markdown file from base64 and checks for correct plain text.",
        args_data={"file_name": "sample.md", "file_base64": "<base64 content>"},
        returns_data={"text": "hello world!"},
    ),
    FunctionTestCasesDataSchema(
        title="Extract text from TXT file base64",
        description="Decodes a sample TXT file from base64 and checks extraction of simple string content.",
        args_data={"file_name": "sample.txt", "file_base64": "<base64 content>"},
        returns_data={"text": "hello world!"},
    ),
]
