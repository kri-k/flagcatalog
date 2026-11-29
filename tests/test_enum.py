import enum
import unittest

from flagcatalog import FlagEnum, block, flag


class FlagEnumTests(unittest.TestCase):
    def test_nested_blocks_capture_string_and_flag_metadata(self):
        class Features(FlagEnum):
            with block("Outer", task="TASK-1"):
                A = flag(descr="First")
                with block("Inner", task="TASK-2"):
                    B = "b"
                C = "c"
            D = "d"

        info = Features.get_flag_description()
        self.assertEqual(info["a"].headers, ("Outer",))
        self.assertEqual(info["a"].description, "First")
        self.assertEqual(info["b"].headers, ("Outer", "Inner"))
        self.assertEqual(info["b"].task, "TASK-2")
        self.assertEqual(info["c"].task, "TASK-1")
        self.assertEqual(info["d"].headers, ())
        self.assertEqual(info["d"].task, "")

    def test_descriptors_and_ignored_attributes_are_not_flags(self):
        class Features(FlagEnum):
            _ignore_ = ["temporary"]
            temporary = object()
            A = flag()

            @property
            def label(self):
                return self.value.upper()

            @classmethod
            def first(cls):
                return cls.A

        self.assertEqual(Features.A.label, "A")
        self.assertIs(Features.first(), Features.A)
        self.assertEqual(list(Features.get_flag_description()), ["a"])

    def test_single_underscore_members(self):
        class Features(FlagEnum):
            _A = "a"
            _B = flag()

        self.assertEqual([item.value for item in Features], ["a", "_b"])
        self.assertEqual(list(Features.get_flag_description()), ["a", "_b"])

    def test_duplicate_names_are_rejected_and_context_is_cleaned(self):
        for first, second in [
            ("same", "same"),
            (flag("same"), flag("same")),
            (flag("same"), "same"),
        ]:
            with self.subTest(first=first, second=second):
                with self.assertRaisesRegex(ValueError, "Duplicate flag name"):

                    class Features(FlagEnum):
                        with block("Group", task="TASK-1"):
                            A = first
                            B = second

                self.assertEqual(flag().headers, ())
                self.assertEqual(flag().task, "")

    def test_auto_uses_standard_enum_generator_arguments(self):
        calls = []

        class Features(FlagEnum):
            def _generate_next_value_(name, start, count, last_values):
                calls.append((name, start, count, last_values))
                return name.lower()

            A = flag()
            B = enum.auto()
            C = flag()

        self.assertEqual([item.value for item in Features], ["a", "b", "c"])
        self.assertEqual(calls, [("A", 1, 0, []), ("B", 1, 1, ["a"]), ("C", 1, 2, ["a", "b"])])

    def test_reused_definition_does_not_reuse_generated_name(self):
        definition = flag(descr="Shared")

        class First(FlagEnum):
            A = definition

        class Second(FlagEnum):
            B = definition

        self.assertEqual(First.A.value, "a")
        self.assertEqual(Second.B.value, "b")
        self.assertIsInstance(definition.name, enum.auto)


if __name__ == "__main__":
    unittest.main()
