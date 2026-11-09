"""Core implementation of :class:`StringArray`.

The array stores all elements back-to-back in one ``bytearray`` and keeps a
list of start offsets.  The end of element ``i`` is the start of element
``i + 1`` (or the current buffer length for the last element).  This avoids
one Python ``str`` object per element, which matters when storing many small
strings: the per-object overhead of a Python string is roughly 49 bytes on a
64-bit build, while an integer offset is 28 bytes and the buffer itself is
contiguous.
"""

from __future__ import annotations

from typing import Iterator, List, Sequence, Union


class StringArray:
    """A compact, growable sequence of strings.

    Elements are stored as UTF-8 bytes in a single internal buffer.  Offsets
    are tracked separately, so iteration does not allocate an intermediate
    list and indexed access is O(1).

    The array is mutable: :meth:`append`, :meth:`extend`, :meth:`insert`,
    :meth:`pop`, and :meth:`__setitem__` are supported.  Deletions are O(n)
    because the buffer is compacted.
    """

    __slots__ = ("_buf", "_offsets")

    def __init__(self, elements: Sequence[str] = ()) -> None:
        """Create an array from an optional iterable of strings.

        ``elements`` is materialised immediately so that a one-shot iterator
        cannot be consumed twice by accident.
        """
        self._buf = bytearray()
        # ``_offsets`` always has the same length as the logical array.  The
        # end of element ``i`` is ``_offsets[i + 1]`` when it exists, else
        # ``len(self._buf)``.
        self._offsets: List[int] = []
        for element in elements:
            self.append(element)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _end(self, index: int) -> int:
        """Return the exclusive end offset of element ``index``."""
        if index + 1 < len(self._offsets):
            return self._offsets[index + 1]
        return len(self._buf)

    def _check_index(self, index: int) -> int:
        """Normalise a possibly-negative index and validate it."""
        n = len(self._offsets)
        if index < 0:
            index += n
        if index < 0 or index >= n:
            raise IndexError("StringArray index out of range")
        return index

    # ------------------------------------------------------------------
    # Sequence protocol
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._offsets)

    def __getitem__(self, index: Union[int, slice]) -> Union[str, "StringArray"]:
        if isinstance(index, slice):
            return StringArray([self[i] for i in range(*index.indices(len(self)))])
        i = self._check_index(index)
        start = self._offsets[i]
        end = self._end(i)
        return bytes(self._buf[start:end]).decode("utf-8")

    def __setitem__(self, index: int, value: str) -> None:
        if not isinstance(index, int):
            raise TypeError("StringArray indices must be integers, not slices")
        i = self._check_index(index)
        encoded = value.encode("utf-8")
        start = self._offsets[i]
        end = self._end(i)
        # Replacing a middle element shifts every later offset.
        delta = len(encoded) - (end - start)
        self._buf[start:end] = encoded
        if delta:
            for j in range(i + 1, len(self._offsets)):
                self._offsets[j] += delta

    def __iter__(self) -> Iterator[str]:
        # Walk offsets directly instead of slicing the buffer repeatedly.
        buf = self._buf
        offsets = self._offsets
        n = len(offsets)
        for i in range(n):
            start = offsets[i]
            end = offsets[i + 1] if i + 1 < n else len(buf)
            yield bytes(buf[start:end]).decode("utf-8")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, StringArray):
            return NotImplemented
        return list(self) == list(other)

    def __repr__(self) -> str:
        return f"StringArray({list(self)!r})"

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def append(self, value: str) -> None:
        """Append ``value`` to the end of the array."""
        encoded = value.encode("utf-8")
        self._offsets.append(len(self._buf))
        self._buf.extend(encoded)

    def extend(self, values: Sequence[str]) -> None:
        """Append every string in ``values``."""
        for value in values:
            self.append(value)

    def insert(self, index: int, value: str) -> None:
        """Insert ``value`` before ``index``.

        ``index`` may be negative, following list semantics: ``-1`` inserts
        before the last element, and ``len(self)`` (or any larger value)
        appends to the end.
        """
        encoded = value.encode("utf-8")
        n = len(self._offsets)
        if index < 0:
            index += n
            if index < 0:
                index = 0
        if index > n:
            index = n
        if index == n:
            self.append(value)
            return
        start = self._offsets[index]
        self._buf[start:start] = encoded
        self._offsets.insert(index, start)
        for j in range(index + 1, len(self._offsets)):
            self._offsets[j] += len(encoded)

    def pop(self, index: int = -1) -> str:
        """Remove and return the element at ``index`` (default: last)."""
        i = self._check_index(index)
        start = self._offsets[i]
        end = self._end(i)
        value = bytes(self._buf[start:end]).decode("utf-8")
        del self._buf[start:end]
        del self._offsets[i]
        delta = end - start
        for j in range(i, len(self._offsets)):
            self._offsets[j] -= delta
        return value

    def clear(self) -> None:
        """Remove all elements."""
        self._buf.clear()
        self._offsets.clear()

    # ------------------------------------------------------------------
    # Convenience
    # ------------------------------------------------------------------

    def to_list(self) -> List[str]:
        """Return a plain list of the elements.

        This is O(n) and allocates one string per element; it exists so that
        callers can hand the data to APIs that expect a list.
        """
        return list(self)

    def total_bytes(self) -> int:
        """Return the number of bytes currently stored in the buffer."""
        return len(self._buf)
