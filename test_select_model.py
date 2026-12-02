"""Run from the repository root: python -m unittest test_select_model -v"""
import json
import os
import tempfile
import unittest
from unittest import mock

import select_model as s

NEON = "models/gemini-4-neon"


class PickTest(unittest.TestCase):
    def test_no_name_gives_the_default(self):
        self.assertEqual(s.pick("/gemini-review"), NEON)
        self.assertEqual(s.pick("please run /gemini-review"), NEON)

    def test_each_name(self):
        self.assertEqual(s.pick("/gemini-review neon"), NEON)
        self.assertEqual(s.pick("/gemini-review hydrogen"), "models/gemini-4-hydrogen")
        self.assertEqual(s.pick("/gemini-review carbon"), "models/gemini-4-carbon")

    def test_case_and_trailing_punctuation(self):
        self.assertEqual(s.pick("/Gemini-Review CARBON"), "models/gemini-4-carbon")
        self.assertEqual(s.pick("/gemini-review hydrogen."), "models/gemini-4-hydrogen")
        self.assertEqual(s.pick("/gemini-review carbon, thanks"), "models/gemini-4-carbon")

    def test_a_name_on_the_next_line_is_ignored(self):
        self.assertEqual(s.pick("/gemini-review\ncarbon"), NEON)

    def test_unknown_name_stops_the_run(self):
        # Any word right after the command is read as a model name, so a plain
        # word such as "now" is refused instead of silently using the default.
        for body in ("/gemini-review neno", "/gemini-review neon2", "/gemini-review please",
                     "/gemini-review now"):
            with self.assertRaises(SystemExit, msg=body):
                s.pick(body)

    def test_shell_characters_never_reach_the_result(self):
        self.assertEqual(s.pick("/gemini-review neon; echo hi"), NEON)
        self.assertEqual(s.pick("/gemini-review $(id)"), NEON)
        self.assertIn(s.pick("/gemini-review carbon && id"), s.MODELS.values())


class MainTest(unittest.TestCase):
    def run_main(self, event):
        with tempfile.TemporaryDirectory() as d:
            event_path, out_path = os.path.join(d, "event.json"), os.path.join(d, "out")
            with open(event_path, "w") as f:
                json.dump(event, f)
            with mock.patch.dict(os.environ, {"GITHUB_EVENT_PATH": event_path, "GITHUB_OUTPUT": out_path}):
                s.main()
            with open(out_path) as f:
                return f.read()

    def test_writes_the_model_to_the_output_file(self):
        self.assertEqual(self.run_main({"comment": {"body": "/gemini-review carbon"}}),
                         "model=models/gemini-4-carbon\n")

    def test_event_without_a_comment_gets_the_default(self):
        self.assertEqual(self.run_main({"issue": {"number": 1}}), f"model={NEON}\n")
        self.assertEqual(self.run_main({"comment": None}), f"model={NEON}\n")


if __name__ == "__main__":
    unittest.main()
