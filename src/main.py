"""Entry point of the application."""

import base64
import logging
import os
import signal
import sys

from pathlib import Path
from mcp.server.fastmcp import FastMCP

import src.handler as handler


LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_FILE = Path(__file__).parent.parent / "server.log"


def setup_logging() -> None:
    """Setup logging to console and file."""

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)


setup_logging()
logger = logging.getLogger("s3_mcp.main")

mcp = FastMCP("S3-MCP")


def handle_shutdown(signum: int, frame) -> None:
    """Handle shutdown signals."""

    logger.info("Server stopped by user")
    os._exit(0)


signal.signal(signal.SIGINT, handle_shutdown)
signal.signal(signal.SIGTERM, handle_shutdown)


@mcp.tool()
async def read_object(path: str) -> str:
    """Read object from S3 bucket.

    Args:
        path: Path to the object in the bucket (e.g., "folder/file.txt")

    Returns:
        Object content encoded as base64 string
    """

    return await handler.read_object(path)


@mcp.tool()
async def write_object(path: str, data_base64: str) -> str:
    """Write object to S3 bucket.

    Args:
        path: Path where to store the object (e.g., "folder/file.txt")
        data_base64: Content to write, encoded as base64 string

    Returns:
        Confirmation message with bytes written
    """

    data = base64.b64decode(data_base64)

    return await handler.write_object(path, data)


@mcp.tool()
async def delete_object(path: str) -> str:
    """Delete object from S3 bucket.

    Args:
        path: Path to the object to delete (e.g., "folder/file.txt")

    Returns:
        Confirmation message
    """

    return await handler.delete_object(path)


@mcp.tool()
async def list_objects(
        dir_path: str = "",
        pattern: str = "*",
        count_from: int = 0,
        count_to: int = 100,
    ) -> list[dict]:
    """List objects in S3 bucket with optional filtering.

    Args:
        dir_path: Directory path to list (e.g., "folder/subfolder"). Empty for root.
        pattern: Glob pattern to filter files (e.g., "*.sql", "log.*", "my-file.jpg")
        count_from: Start index for pagination (0-based)
        count_to: End index for pagination (exclusive)

    Returns:
        List of objects with path, size, and last_modified fields
    """

    return await handler.list_objects(dir_path, pattern, count_from, count_to)


if __name__ == "__main__":
    logger.info("Starting S3-MCP server")

    mcp.run()
