import unittest
from pathlib import Path

from minirepeat import LanguageError, run


EXAMPLES = Path(__file__).parent / "examples"


def example(name: str, *inputs: int) -> int:
    return run((EXAMPLES / f"{name}.mr").read_text(encoding="utf-8"), list(inputs))


class MiniRepeatTests(unittest.TestCase):
    def test_examples(self):
        for name, inputs, expected in [
            ("addition", (2, 3), 5),
            ("half", (0,), 0),
            ("half", (5,), 2),
            ("half", (6,), 3),
            ("factorial", (0,), 1),
            ("factorial", (5,), 120),
            ("fibonacci", (0,), 0),
            ("fibonacci", (1,), 1),
            ("fibonacci", (6,), 8),
            ("repeat_snapshot", (0,), 0),
            ("repeat_snapshot", (3,), 3),
        ]:
            with self.subTest(name=name, inputs=inputs):
                self.assertEqual(example(name, *inputs), expected)

    def test_expression_precedence_and_if(self):
        source = "if input0 == 1 { result := 2 + 3 * 4; } else { result := (2 + 3) * 4; }"
        self.assertEqual(run(source, [1]), 14)
        self.assertEqual(run(source, [0]), 20)

    def test_repeat_snapshots_count_while_while_rechecks(self):
        for value in (0, 1, 3):
            with self.subTest(value=value):
                self.assertEqual(example("repeat_snapshot", value), value)
                self.assertEqual(example("while_recheck", value), 1 if value > 0 else 0)

    def test_nested_repeat_and_count_expression(self):
        source = "result := 0; repeat input0 + 1 times { repeat 2 times { result := result + 1; } }"
        self.assertEqual(run(source, [2]), 6)

    def test_errors(self):
        cases = [
            ("result := missing;", [0], "Undefined variable"),
            ("repeat -1 times { result := 1; }", [0], "non-negative"),
            ("x := 1;", [0], "did not assign result"),
            ("result := 1", [0], "Expected ';'"),
            ("result := 1 @ 2;", [0], "Unexpected character"),
            ("result := input0;", [-1], "non-negative"),
            ("result := input0;", [], "at least one"),
        ]
        for source, inputs, message in cases:
            with self.subTest(source=source, inputs=inputs):
                with self.assertRaisesRegex(LanguageError, message):
                    run(source, inputs)


if __name__ == "__main__":
    unittest.main()
