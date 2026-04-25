from typing import Any

from _system.io_processor.json_file_processor import JsonBase64StorageConverter


async def process_input(
    data: dict[str, Any], url_fields: list[str] | None = None
) -> dict[str, Any]:
    """Takes input data and replaces base64-encoded files with file storage references

    Args:
        data: Input data dictionary
        url_fields: List of field names that should be converted to URLs instead of base64.
                   These are fields marked with EXECUTOR_FILE_URL in their descriptions.
    """
    return await JsonBase64StorageConverter(
        data, url_fields=url_fields
    ).restore_base64_from_storage()


async def process_output(data: dict[str, Any]) -> dict[str, Any]:
    """Takes output data and replaces file storage references with base64-encoded files"""
    return await JsonBase64StorageConverter(
        data
    ).replace_base64_with_storage_references()
