"""Space Efficient String Array.

Concatenates string elements into a single internal buffer and tracks
boundaries, enabling iteration and indexed access with minimal pointer
overhead.
"""

from .core import StringArray

__all__ = ["StringArray"]
