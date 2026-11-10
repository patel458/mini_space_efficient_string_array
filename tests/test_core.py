import unittest

from mini_space_efficient_string_array import StringArray


class TestConstruction(unittest.TestCase):
    def test_empty(self):
        arr = StringArray()
        self.assertEqual(len(arr), 0)
        self.assertEqual(list(arr), [])
        self.assertEqual(arr.total_bytes(), 0)

    def test_from_sequence(self):
        arr = StringArray(["a", "bb", "ccc"])
        self.assertEqual(len(arr), 3)
        self.assertEqual(list(arr), ["a", "bb", "ccc"])
        self.assertEqual(arr.total_bytes(), 6)

    def test_from_generator(self):
        arr = StringArray(x for x in ["one", "two"])
        self.assertEqual(list(arr), ["one", "two"])

    def test_unicode(self):
        arr = StringArray(["caf\u00e9", "\u4e2d\u6587"])
        self.assertEqual(arr[0], "caf\u00e9")
        self.assertEqual(arr[1], "\u4e2d\u6587")
        self.assertEqual(arr.total_bytes(), len("caf\u00e9".encode("utf-8")) + len("\u4e2d\u6587".encode("utf-8")))


class TestIndexing(unittest.TestCase):
    def setUp(self):
        self.arr = StringArray(["alpha", "beta", "gamma"])

    def test_positive(self):
        self.assertEqual(self.arr[0], "alpha")
        self.assertEqual(self.arr[1], "beta")
        self.assertEqual(self.arr[2], "gamma")

    def test_negative(self):
        self.assertEqual(self.arr[-1], "gamma")
        self.assertEqual(self.arr[-3], "alpha")

    def test_out_of_range(self):
        with self.assertRaises(IndexError):
            _ = self.arr[3]
        with self.assertRaises(IndexError):
            _ = self.arr[-4]

    def test_slice(self):
        sliced = self.arr[1:]
        self.assertIsInstance(sliced, StringArray)
        self.assertEqual(list(sliced), ["beta", "gamma"])
        self.assertEqual(list(self.arr[::-1]), ["gamma", "beta", "alpha"])

    def test_setitem(self):
        self.arr[1] = "BETA"
        self.assertEqual(list(self.arr), ["alpha", "BETA", "gamma"])
        self.arr[-1] = "G"
        self.assertEqual(list(self.arr), ["alpha", "BETA", "G"])

    def test_setitem_grow_shrink(self):
        self.arr[0] = "a much longer string"
        self.assertEqual(list(self.arr), ["a much longer string", "beta", "gamma"])
        self.arr[0] = "x"
        self.assertEqual(list(self.arr), ["x", "beta", "gamma"])

    def test_setitem_slice_rejected(self):
        with self.assertRaises(TypeError):
            self.arr[0:2] = ["x", "y"]


class TestMutation(unittest.TestCase):
    def test_append(self):
        arr = StringArray()
        arr.append("one")
        arr.append("two")
        self.assertEqual(list(arr), ["one", "two"])

    def test_extend(self):
        arr = StringArray(["a"])
        arr.extend(["b", "c"])
        self.assertEqual(list(arr), ["a", "b", "c"])

    def test_insert_front_middle_end(self):
        arr = StringArray(["b", "d"])
        arr.insert(0, "a")
        arr.insert(2, "c")
        arr.insert(100, "e")
        self.assertEqual(list(arr), ["a", "b", "c", "d", "e"])

    def test_insert_negative(self):
        arr = StringArray(["a", "c"])
        arr.insert(-1, "b")
        self.assertEqual(list(arr), ["a", "b", "c"])

    def test_pop(self):
        arr = StringArray(["a", "b", "c"])
        self.assertEqual(arr.pop(), "c")
        self.assertEqual(arr.pop(0), "a")
        self.assertEqual(list(arr), ["b"])

    def test_pop_empty(self):
        arr = StringArray()
        with self.assertRaises(IndexError):
            arr.pop()

    def test_clear(self):
        arr = StringArray(["a", "b"])
        arr.clear()
        self.assertEqual(len(arr), 0)
        self.assertEqual(arr.total_bytes(), 0)


class TestEqualityAndRepr(unittest.TestCase):
    def test_eq(self):
        self.assertEqual(StringArray(["a", "b"]), StringArray(["a", "b"]))
        self.assertNotEqual(StringArray(["a"]), StringArray(["b"]))

    def test_eq_other_type(self):
        self.assertNotEqual(StringArray(["a"]), ["a"])

    def test_repr(self):
        self.assertEqual(repr(StringArray(["a"])), "StringArray(['a'])")


class TestToFromList(unittest.TestCase):
    def test_round_trip(self):
        original = ["", "a", "bb", "ccc"]
        arr = StringArray(original)
        self.assertEqual(arr.to_list(), original)

    def test_empty_strings(self):
        arr = StringArray(["", "", "x"])
        self.assertEqual(arr[0], "")
        self.assertEqual(arr[1], "")
        self.assertEqual(arr[2], "x")
        self.assertEqual(arr.total_bytes(), 1)


if __name__ == "__main__":
    unittest.main()
