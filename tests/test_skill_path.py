"""phone-harness skill resolves SKILL.md from a checkout."""

from __future__ import annotations

import _bootstrap  # noqa: F401
import unittest

from phone_harness.run import skill_path


class TestSkillPath(unittest.TestCase):
    def test_checkout_skill_file(self):
        path = skill_path()
        self.assertEqual(path.name, "SKILL.md")
        self.assertTrue(path.is_file())
        text = path.read_text(encoding="utf-8")
        self.assertIn("phone-harness", text[:400])


if __name__ == "__main__":
    unittest.main()
