"""
Utility functions for pdf2pptx-ultra.
"""

from pathlib import Path
from typing import Any


def ensure_dir(path: str | Path) -> Path:
    """Ensure a directory exists, creating it if necessary."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_file_stem(path: str | Path) -> str:
    """Get the file name without extension."""
    return Path(path).stem


def points_to_emu(points: float) -> int:
    """Convert points to English Metric Units (EMU)."""
    return int(points * 914400 / 72)


def emu_to_points(emu: int) -> float:
    """Convert English Metric Units (EMU) to points."""
    return emu * 72 / 914400


def points_to_inches(points: float) -> float:
    """Convert points to inches."""
    return points / 72


def inches_to_points(inches: float) -> float:
    """Convert inches to points."""
    return inches * 72


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert RGB values to hex color string."""
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color string to RGB values."""
    hex_color = hex_color.lstrip("#")
    return (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )


def safe_filename(name: str) -> str:
    """Convert a string to a safe filename."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")
    return name.strip()


class Timer:
    """Simple timer context manager."""
    
    def __init__(self):
        self.elapsed: float = 0.0
        self._start: float = 0.0
    
    def __enter__(self):
        import time
        self._start = time.perf_counter()
        return self
    
    def __exit__(self, *args):
        import time
        self.elapsed = time.perf_counter() - self._start
