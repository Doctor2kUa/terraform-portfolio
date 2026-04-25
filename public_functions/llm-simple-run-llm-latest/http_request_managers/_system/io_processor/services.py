from typing import Any

from _system.io_processor.json_file_processor import JsonBase64StorageConverter


async def process_input(data: dict[str, Any]) -> dict[str, Any]:
    """Takes input data and replaces base64-encoded files with file storage references"""
    return await JsonBase64StorageConverter(data).restore_base64_from_storage()


async def process_output(data: dict[str, Any]) -> dict[str, Any]:
    """Takes output data and replaces file storage references with base64-encoded files"""
    return await JsonBase64StorageConverter(
        data
    ).replace_base64_with_storage_references()
