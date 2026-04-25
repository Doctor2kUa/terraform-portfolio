import base64
import uuid
from typing import Optional

import aioboto3
from _system.consts import GT_S3_BUCKET_NAME
from _system.logger import logger_
from botocore.exceptions import ClientError, NoCredentialsError


class S3FileProcessor:
    """
    Asynchronous S3 file processor for AWS Lambda environments.
    Handles base64 file storage and retrieval operations.
    """

    def __init__(self) -> None:
        self._bucket_name = GT_S3_BUCKET_NAME
        self._session = aioboto3.Session()
        self.storage_service = "s3"

    @property
    def bucket_name(self) -> str:
        """Get the S3 bucket name."""
        return self._bucket_name

    @property
    def object_key_prefix(self) -> str:
        """
        Returns folder the same as bucket name.
        Required for minio (on premise), bc executor uploads to this folder in bucket
        """
        return self.bucket_name + "/"

    async def create_file_base64(
        self,
        file_base64: str,
        object_key: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> str:
        """
        Upload a base64-encoded file to S3.

        Args:
            file_base64: Base64-encoded file content
            object_key: Optional S3 object key. If not provided, generates UUID
            content_type: Optional MIME type for the file

        Returns:
            The S3 object key of the uploaded file

        Raises:
            ValueError: If file_base64 is invalid
            ClientError: If S3 operation fails
        """
        if not file_base64:
            raise ValueError("file_base64 cannot be empty")

        if object_key is None:
            object_key = f"{uuid.uuid4()}"

        try:
            # Decode base64 content
            file_content = base64.b64decode(file_base64)

            # Prepare S3 upload parameters
            put_kwargs = {
                "Bucket": self.bucket_name,
                "Key": self.object_key_prefix + object_key,
                "Body": file_content,
            }

            if content_type:
                put_kwargs["ContentType"] = content_type

            # Upload to S3
            async with self._session.client("s3") as s3_client:
                await s3_client.put_object(**put_kwargs)

            logger_.info(f"Successfully uploaded file to S3: {object_key}")
            return object_key

        except base64.binascii.Error as e:
            logger_.error(f"Invalid base64 content: {e}")
            raise ValueError(f"Invalid base64 content: {e}") from e
        except NoCredentialsError as e:
            logger_.error(f"AWS credentials not found: {e}")
            raise ClientError(
                error_response={
                    "Error": {"Code": "NoCredentialsError", "Message": str(e)}
                },
                operation_name="put_object",
            ) from e
        except ClientError as e:
            logger_.error(f"S3 upload failed for key {object_key}: {e}")
            raise
        except Exception as e:
            logger_.error(f"Unexpected error during S3 upload: {e}", exc=e)
            raise ClientError(
                error_response={"Error": {"Code": "InternalError", "Message": str(e)}},
                operation_name="put_object",
            ) from e

    async def get_file_base64(self, object_key: str) -> str:
        """
        Download a file from S3 and return as base64-encoded string.

        Args:
            object_key: S3 object key to download

        Returns:
            Base64-encoded file content

        Raises:
            ValueError: If object_key is empty
            ClientError: If S3 operation fails
        """
        if not object_key:
            raise ValueError("object_key cannot be empty")

        try:
            logger_.info(f"Downloading file from S3: {object_key}")

            # Download from S3
            async with self._session.client("s3") as s3_client:
                response = await s3_client.get_object(
                    Bucket=self.bucket_name, Key=self.object_key_prefix + object_key
                )

                # Read the file content
                async with response["Body"] as stream:
                    file_content = await stream.read()

            # Encode to base64
            file_base64 = base64.b64encode(file_content).decode("utf-8")

            logger_.info(f"Successfully downloaded file from S3: {object_key}")
            return file_base64

        except NoCredentialsError as e:
            logger_.error(f"AWS credentials not found: {e}")
            raise ClientError(
                error_response={
                    "Error": {"Code": "NoCredentialsError", "Message": str(e)}
                },
                operation_name="get_object",
            ) from e
        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchKey":
                logger_.error(f"File not found in S3: {object_key}")
            else:
                logger_.error(f"S3 download failed for key {object_key}: {e}")
            raise
        except Exception as e:
            logger_.error(f"Unexpected error during S3 download: {e}", exc=e)
            raise ClientError(
                error_response={"Error": {"Code": "InternalError", "Message": str(e)}},
                operation_name="get_object",
            ) from e

    async def delete_file(self, object_key: str) -> bool:
        """
        Delete a file from S3.

        Args:
            object_key: S3 object key to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        if not object_key:
            raise ValueError("object_key cannot be empty")

        try:
            async with self._session.client("s3") as s3_client:
                await s3_client.delete_object(
                    Bucket=self.bucket_name, Key=self.object_key_prefix + object_key
                )

            logger_.info(f"Successfully deleted file from S3: {object_key}")
            return True

        except ClientError as e:
            logger_.error(f"S3 deletion failed for key {object_key}: {e}")
            return False
        except Exception as e:
            logger_.error(f"Unexpected error during S3 deletion: {e}", exc=e)
            return False

    async def file_exists(self, object_key: str) -> bool:
        """
        Check if a file exists in S3.

        Args:
            object_key: S3 object key to check

        Returns:
            True if file exists, False otherwise
        """
        if not object_key:
            return False

        try:
            async with self._session.client("s3") as s3_client:
                await s3_client.head_object(
                    Bucket=self.bucket_name, Key=self.object_key_prefix + object_key
                )
            return True

        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchKey":
                return False
            logger_.error(f"Error checking file existence for key {object_key}: {e}")
            return False
        except Exception as e:
            logger_.error(f"Unexpected error checking file existence: {e}", exc=e)
            return False

    async def generate_presigned_url(
        self, object_key: str, expiration: int = 3600
    ) -> str:
        """
        Generate a presigned URL for file access.

        Args:
            object_key: S3 object key
            expiration: URL expiration time in seconds (default: 1 hour)

        Returns:
            Presigned URL string
        """
        if not object_key:
            raise ValueError("object_key cannot be empty")

        try:
            async with self._session.client("s3") as s3_client:
                presigned_url = await s3_client.generate_presigned_url(
                    "get_object",
                    Params={
                        "Bucket": self.bucket_name,
                        "Key": self.object_key_prefix + object_key,
                    },
                    ExpiresIn=expiration,
                )

            logger_.info(f"Generated presigned URL for key {object_key}")
            return presigned_url

        except NoCredentialsError as e:
            logger_.error(f"AWS credentials not found: {e}")
            raise ClientError(
                error_response={
                    "Error": {"Code": "NoCredentialsError", "Message": str(e)}
                },
                operation_name="generate_presigned_url",
            ) from e
        except ClientError as e:
            logger_.error(f"Failed to generate presigned URL for key {object_key}: {e}")
            raise
        except Exception as e:
            logger_.error(f"Unexpected error generating presigned URL: {e}", exc=e)
            raise ClientError(
                error_response={"Error": {"Code": "InternalError", "Message": str(e)}},
                operation_name="generate_presigned_url",
            ) from e


# Global instance for use throughout the application
s3_file_processor = S3FileProcessor()
