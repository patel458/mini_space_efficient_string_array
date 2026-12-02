# mini_space_efficient_string_array

Stores many strings in one contiguous UTF-8 buffer plus a list of offsets, so iteration and indexed access do not pay a per-string object header.

```python
from mini_space_efficient_string_array import StringArray

arr = StringArray(["alpha", "beta", "gamma"])
arr.append("delta")
arr.insert(1, "inserted")

assert arr[0] == "alpha"
assert arr[-1] == "delta"
assert list(arr) == ["alpha", "inserted", "beta", "gamma", "delta"]
assert arr.to_list() == ["alpha", "inserted", "beta", "gamma", "delta"]
assert arr.total_bytes() == sum(len(s.encode("utf-8")) for s in arr)
```

## Why this exists

A Python `list[str]` with ten thousand short strings allocates ten thousand separate `str` objects. Each object carries a header, a length, a hash cache, and a pointer to its own bytes. For workloads that mostly iterate or index such a list, that overhead dominates. `StringArray` keeps one `bytearray` and a parallel list of integer offsets. The trade-off is that mutation in the middle of the array is O(n) because offsets after the edit must be shifted, and `__setitem__` is restricted to integer indices rather than slices.

## The awkward edge

Slicing returns a new `StringArray`, not a list. This is deliberate: slicing a `StringArray` should preserve the compact representation. If you want a list, call `to_list()` on the result. Also, `__setitem__` rejects slice assignment with `TypeError`; use `insert`, `pop`, or `clear` for structural edits.

The class is not thread-safe. It is also not a drop-in replacement for `list` in code that relies on slice assignment or on `list`-specific methods such as `sort` and `reverse`.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

## Limitations

Values are coerced to floats, so very large integers lose precision. If you need
exact integer aggregates over a window, this is the wrong tool.

