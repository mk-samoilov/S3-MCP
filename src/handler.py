"""Handler for tools."""

import base64
import logging

from src.s3_api import ObjectInfo, s3_client


logger = logging.getLogger("s3_mcp.handler")


async def read_object(path: str) -> str:
    """Read object from S3 and return as base64."""

    logger.debug("Reading object: %s", path)

    data = await s3_client.read_object(path)
    logger.info("Read %d bytes from %s", len(data), path)

    return base64.b64encode(data).decode("ascii")


async def write_object(path: str, data: bytes) -> str:
    """Write object to S3."""

    logger.debug("Writing %d bytes to %s", len(data), path)

    await s3_client.write_object(path, data)
    logger.info("Written %d bytes to %s", len(data), path)

    return f"Written {len(data)} bytes to {path}"


async def delete_object(path: str) -> str:
    """Delete object from S3."""

    logger.info("Deleting object: %s", path)
    await s3_client.delete_object(path)

    logger.info("Deleted %s", path)

    return f"Deleted {path}"


async def list_objects(
        dir_path: str,
        pattern: str = "*",
        count_from: int = 0,
        count_to: int = 100,
    ) -> list[dict]:
    """List objects in S3 with optional pattern filtering."""

    logger.info("Listing objects: dir=%s, pattern=%s, range=[%d:%d]", dir_path, pattern, count_from, count_to)
    objects: list[ObjectInfo] = await s3_client.list_objects(
        dir_path, pattern, count_from, count_to
    )
    logger.info("Found %d objects", len(objects))

    return [
        {
            "path": obj.path,
            "size": obj.size,
            "last_modified": obj.last_modified.isoformat(),
        }
        for obj in objects
    ]
