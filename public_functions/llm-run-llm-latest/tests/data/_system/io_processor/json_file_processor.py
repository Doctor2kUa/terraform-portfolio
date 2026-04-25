import base64
import json
from asyncio import gather as async_gather
from contextlib import suppress
from dataclasses import dataclass

from _system.logger import logger_
from pydantic import BaseModel

from _system.io_processor.s3_file_processor import s3_file_processor
from _system.io_processor.data_models.enums import DataValuePathTypes
from _system.io_processor.data_models.schemas import (
    PathDataType,
)
from _system.io_processor.data_models.common import PathDataByKeySchema, PathDataByIndexSchema

from datetime import datetime, time
from typing import Union, Any


@dataclass
class PathDataToFileBase64:
    path_data: list[PathDataType]
    file_base64: str
    mime_type: str


class FileStorageData(BaseModel):
    storage: str
    bucket_name: str
    object_key: str
    mime_type: str | None = None
    size: int = 0
    # file_name: str | None = None


@dataclass
class PathDataToFileStorage:
    path_data: list[PathDataType]
    file_storage_data: FileStorageData


JsonEntryScalar = Union[str, bytes, int, float, bool, datetime, time, None]
JsonEntryPrimitiveType = Union[
    JsonEntryScalar,
    list[Any],
    dict[str, Any],
]


class JsonBase64StorageConverter:
    def __init__(
        self,
        data: JsonEntryPrimitiveType,
    ) -> None:
        self._s3_processor = s3_file_processor  # Updated to use S3 processor
        self._data = data
        self._file_storage_data_str_length_limit = 1000
        self._base64_min_length = 100

    async def replace_base64_with_storage_references(self) -> JsonEntryPrimitiveType:
        """
        Finds base64-encoded files in self._data, uploads them to S3 storage,
        and replaces the base64 strings with FileStorageData JSON strings.
        """
        paths_data_to_files_base64_data = self._create_paths_data_to_files_base64_data()

        tasks_result = await async_gather(
            *[
                self._s3_processor.create_file_base64(
                    file_base64=path_data_to_file_base64.file_base64,
                    content_type=path_data_to_file_base64.mime_type,
                )
                for path_data_to_file_base64 in paths_data_to_files_base64_data
            ],
            return_exceptions=True,
        )

        for path_data_to_file_base64, task_result in zip(
            paths_data_to_files_base64_data, tasks_result
        ):
            if isinstance(task_result, Exception):
                logger_.error(
                    f"Error while creating file {task_result}",
                )
                continue

            file_storage_data = FileStorageData(
                storage=self._s3_processor.storage_service,
                bucket_name=self._s3_processor.bucket_name,
                object_key=task_result,
                mime_type=path_data_to_file_base64.mime_type,
                size=len(path_data_to_file_base64.file_base64),
            )

            try:
                if len(path_data_to_file_base64.path_data) == 0:
                    self._data = file_storage_data.model_dump_json()
                else:
                    self._replace_value_by_path(
                        path=path_data_to_file_base64.path_data,
                        new_value=file_storage_data.model_dump_json(),
                    )
            except Exception as e:
                logger_.error(
                    f"Error while replacing value by path: {path_data_to_file_base64.path_data}",
                )
        return self._data

    async def restore_base64_from_storage(self) -> JsonEntryPrimitiveType:
        paths_to_restore = self._create_paths_to_file_storage_entries()

        tasks = await async_gather(
            *[
                self._s3_processor.get_file_base64(
                    object_key=path_to_restore.file_storage_data.object_key
                )
                for path_to_restore in paths_to_restore
            ],
            return_exceptions=True,
        )

        for path_to_restore, base64_result in zip(paths_to_restore, tasks):
            if isinstance(base64_result, Exception):
                logger_.error(
                    f"Error while restoring file from storage: {base64_result}",
                )
                continue

            try:
                self._replace_value_by_path(
                    path=path_to_restore.path_data,
                    new_value=base64_result,  # type: ignore[arg-type]
                )
            except Exception as e:
                logger_.error(
                    f"Error while replacing restored base64 at path: {path_to_restore.path_data}",
                )
        return self._data

    def _replace_value_by_path(
        self,
        path: list[PathDataType],
        new_value: str,
    ) -> None:
        """
        Replaces value in self._data at the given path with new_value.
        """
        current = self._data
        for step in path[:-1]:
            if isinstance(step, PathDataByKeySchema):
                current = current[step.key]  # type: ignore[call-overload, index]
            elif isinstance(step, PathDataByIndexSchema):
                current = current[step.index]  # type: ignore[index]
            else:
                raise TypeError(f"Unsupported path type: {type(step)}")

        last_step = path[-1]
        if last_step.type_ == DataValuePathTypes.KEY:
            current[last_step.key] = new_value  # type: ignore[index]
        elif last_step.type_ == DataValuePathTypes.INDEX:
            current[last_step.index] = new_value  # type: ignore[index]
        else:
            raise TypeError(f"Unsupported path type: {type(last_step)}")

    def _create_paths_to_file_storage_entries(self) -> list[PathDataToFileStorage]:
        def _traverse(
            data: JsonEntryPrimitiveType, path_data: list[PathDataType]
        ) -> list[PathDataToFileStorage]:
            results: list[PathDataToFileStorage] = []

            if (
                isinstance(data, str)
                and len(data) < self._file_storage_data_str_length_limit
            ):
                with suppress(Exception):
                    parsed = json.loads(data)
                    if isinstance(parsed, dict):
                        file_storage_data = FileStorageData.model_validate(parsed)
                        results.append(
                            PathDataToFileStorage(
                                path_data=path_data,
                                file_storage_data=file_storage_data,
                            )
                        )

            elif isinstance(data, list):
                for i, item in enumerate(data):
                    results.extend(
                        _traverse(
                            item,
                            path_data + [PathDataByIndexSchema(index=i)],
                        )
                    )
            elif isinstance(data, dict):
                for k, v in data.items():
                    results.extend(
                        _traverse(v, path_data + [PathDataByKeySchema(key=k)])
                    )

            return results

        return _traverse(self._data, [])

    def _create_paths_data_to_files_base64_data(self) -> list[PathDataToFileBase64]:
        def _traverse(
            data: JsonEntryPrimitiveType, path: list[PathDataType]
        ) -> list[PathDataToFileBase64]:
            result: list[PathDataToFileBase64] = []

            if isinstance(data, str) and len(data) >= self._base64_min_length:
                if self._get_base64_file_type(data) is True:
                    mime_type = "application/octet-stream"
                    result.append(
                        PathDataToFileBase64(
                            path_data=path,
                            file_base64=data,
                            mime_type=mime_type,
                        )
                    )
            elif isinstance(data, list):
                for i, item in enumerate(data):
                    new_path = path + [PathDataByIndexSchema(index=i)]
                    result.extend(_traverse(item, new_path))
            elif isinstance(data, dict):
                for k, v in data.items():
                    new_path = path + [PathDataByKeySchema(key=k)]
                    result.extend(_traverse(v, new_path))

            return result

        return _traverse(self._data, [])

    @staticmethod
    def _get_base64_file_type(b64_string: str) -> bool:
        try:
            base64.b64decode(b64_string, validate=True)
            return True
        except Exception:
            return False
