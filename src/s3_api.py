"""S3 API (Client)."""

import fnmatch
import logging

from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import AsyncIterator

import aioboto3

from src.config import settings


logger = logging.getLogger("s3_mcp.s3_api")


@dataclass
class ObjectInfo:
    path: str
    size: int
    last_modified: datetime


class S3Client:
    def __init__(self) -> None:
        self._session = aioboto3.Session()
        logger.info("S3Client initialized for bucket: %s", settings.s3_bucket_name)

    @asynccontextmanager
    async def _get_client(self) -> AsyncIterator:
        async with self._session.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key,
            verify=settings.s3_verify_ssl,
        ) as client:
            yield client

    async def read_object(self, path: str) -> bytes:
        logger.debug("S3 get_object: %s", path)
        async with self._get_client() as client:
            response = await client.get_object(
                Bucket=settings.s3_bucket_name,
                Key=path,
            )
            async with response["Body"] as stream:
                return await stream.read()

    async def write_object(self, path: str, data: bytes) -> None:
        logger.debug("S3 put_object: %s (%d bytes)", path, len(data))
        async with self._get_client() as client:
            await client.put_object(
                Bucket=settings.s3_bucket_name,
                Key=path,
                Body=data,
            )

    async def delete_object(self, path: str) -> None:
        logger.debug("S3 delete_object: %s", path)
        async with self._get_client() as client:
            await client.delete_object(
                Bucket=settings.s3_bucket_name,
                Key=path,
            )

    async def list_objects(
        self,
        dir_path: str,
        pattern: str,
        count_from: int,
        count_to: int,
    ) -> list[ObjectInfo]:
        prefix = dir_path.rstrip("/") + "/" if dir_path else ""
        logger.debug("S3 list_objects_v2: prefix=%s", prefix)

        async with self._get_client() as client:
            paginator = client.get_paginator("list_objects_v2")

            objects: list[ObjectInfo] = []
            async for page in paginator.paginate(
                Bucket=settings.s3_bucket_name,
                Prefix=prefix,
            ):
                for obj in page.get("Contents", []):
                    key: str = obj["Key"]
                    filename = key.rsplit("/", 1)[-1]

                    if fnmatch.fnmatch(filename, pattern):
                        objects.append(
                            ObjectInfo(
                                path=key,
                                size=obj["Size"],
                                last_modified=obj["LastModified"],
                            )
                        )

            objects.sort(key=lambda x: x.path)
            return objects[count_from:count_to]


s3_client = S3Client()
