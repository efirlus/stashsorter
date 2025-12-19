"""
Cache Manager for managing cache files.

This module provides functionality to clean up cache files
generated during scene sorting operations.
"""

import os
from pathlib import Path
from typing import List
from lib.logger import get_logger

logger = get_logger(__name__)


def get_cache_files(cache_dir: str = "cache") -> List[Path]:
    """
    Get list of cache files in cache directory.

    Args:
        cache_dir: Cache directory path

    Returns:
        List of cache file paths
    """
    cache_path = Path(cache_dir)

    if not cache_path.exists():
        return []

    # Get all JSON files
    cache_files = list(cache_path.glob("*.json"))
    cache_files.extend(cache_path.glob("*.pkl"))

    return sorted(cache_files, key=lambda f: f.stat().st_mtime, reverse=True)


def get_cache_size(cache_dir: str = "cache") -> int:
    """
    Get total size of cache files in bytes.

    Args:
        cache_dir: Cache directory path

    Returns:
        Total cache size in bytes
    """
    cache_files = get_cache_files(cache_dir)
    total_size = sum(f.stat().st_size for f in cache_files if f.exists())
    return total_size


def get_cache_file_count(cache_dir: str = "cache") -> int:
    """
    Get number of cache files.

    Args:
        cache_dir: Cache directory path

    Returns:
        Number of cache files
    """
    return len(get_cache_files(cache_dir))


def clean_cache(cache_dir: str = "cache", keep_recent: int = 0):
    """
    Clean cache files.

    Args:
        cache_dir: Cache directory path
        keep_recent: Number of recent files to keep (0 = delete all)
    """
    try:
        cache_files = get_cache_files(cache_dir)

        if not cache_files:
            logger.info("No cache files to clean")
            return

        # Files to delete
        if keep_recent == 0:
            files_to_delete = cache_files
        else:
            files_to_delete = cache_files[keep_recent:]

        if not files_to_delete:
            logger.info(f"No cache files to delete (keeping recent {keep_recent})")
            return

        # Delete files
        deleted_count = 0
        deleted_size = 0

        for file_path in files_to_delete:
            try:
                file_size = file_path.stat().st_size
                file_path.unlink()
                deleted_count += 1
                deleted_size += file_size
                logger.debug(f"Deleted cache file: {file_path.name}")
            except Exception as e:
                logger.warning(f"Failed to delete {file_path.name}: {e}")

        # Log summary
        size_mb = deleted_size / (1024 * 1024)
        logger.info(
            f"Cache cleanup: deleted {deleted_count} files ({size_mb:.2f} MB)"
        )

    except Exception as e:
        logger.warning(f"Cache cleanup failed: {e}")
        # Don't raise - cleanup failure should not stop program
