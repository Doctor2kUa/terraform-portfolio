import pytest
from main import InputDataSchema, main_func

files_names_types = {
    "image": [
        "file_test.jpg",
        "file_test.jpeg",
        "file_test.png",
        "file_test.gif",
        "file_test.bmp",
        "file_test.webp",
    ],
    "audio": [
        "file_test.mp3",
        "file_test.wav",
        "file_test.flac",
        "file_test.aac",
        "file_test.ogg",
        "file_test.m4a",
    ],
    "video": [
        "file_test.mp4",
        "file_test.mkv",
        "file_test.mov",
        "file_test.avi",
        "file_test.flv",
        "file_test.wmv",
        "file_test.webm",
    ],
    "document": [
        "file_test.docx",
        "file_test.doc",
        "file_test.pdf",
    ],
    None: [
        "file_test.qwe",
        "file_test.asd",
        "file_test.zxc",
    ],
}


@pytest.mark.asyncio
async def test_file_type():
    for file_type, file_extensions in files_names_types.items():
        for file_name in file_extensions:
            input_data = InputDataSchema(file_name=file_name)
            result = await main_func(input_data)
            assert result.file_type == file_type
