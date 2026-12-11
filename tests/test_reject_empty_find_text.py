"""Empty find_text/tap_text query must not match every OCR box."""

from __future__ import annotations

import _bootstrap  # noqa: F401
import importlib
import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _install_mac_stubs() -> None:
    """phone_harness.ocr imports Quartz/Vision; stub them on non-Mac hosts."""
    for name in ("Quartz", "Vision", "Foundation", "AppKit", "ApplicationServices"):
        if name not in sys.modules:
            sys.modules[name] = types.ModuleType(name)
    q = sys.modules["Quartz"]
    for attr in (
        "CGEventCreateKeyboardEvent", "CGEventSetFlags", "CGEventPostToPid",
        "kCGEventFlagMaskShift", "CGWindowListCopyWindowInfo",
        "kCGWindowListOptionOnScreenOnly", "kCGNullWindowID",
    ):
        if not hasattr(q, attr):
            setattr(q, attr, MagicMock())


def _load_helpers():
    _install_mac_stubs()
    os.environ["PHONE_HARNESS_BACKGROUND"] = "0"
    for mod in (
        "phone_harness.ocr",
        "phone_harness.mirror",
        "phone_harness.helpers",
        "phone_harness.background",
    ):
        sys.modules.pop(mod, None)

    ocr = types.ModuleType("phone_harness.ocr")
    sys.modules["phone_harness.ocr"] = ocr

    mirror = types.ModuleType("phone_harness.mirror")
    for name in (
        "tap", "long_press", "drag", "press", "type_text", "activate",
        "find_window", "ensure_window", "running_app", "capture",
        "is_frontmost", "scroll_wheel",
    ):
        setattr(mirror, name, MagicMock())
    sys.modules["phone_harness.mirror"] = mirror

    import phone_harness.helpers as helpers
    importlib.reload(helpers)
    return helpers


class TestRejectEmptyFindText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helpers = _load_helpers()

    def test_find_text_rejects_empty(self):
        with self.assertRaises(ValueError):
            self.helpers.find_text("")
        with self.assertRaises(ValueError):
            self.helpers.find_text("   ")

    def test_tap_text_rejects_empty_before_ocr(self):
        with patch.object(self.helpers, "ocr") as ocr:
            with self.assertRaises(ValueError):
                self.helpers.tap_text("")
            ocr.assert_not_called()

    def test_tap_text_index_out_of_range(self):
        boxes = [{"text": "Hi", "x": 1, "y": 2, "w": 3, "h": 4, "confidence": 1.0}]
        with patch.object(self.helpers, "ocr", return_value=boxes):
            with self.assertRaises(RuntimeError) as cm:
                self.helpers.tap_text("Hi", index=3)
        self.assertIn("out of range", str(cm.exception))

    def test_tap_icon_index_out_of_range(self):
        boxes = [{
            "text": "Weather", "x": 10, "y": 40, "w": 8, "h": 4, "confidence": 1.0,
        }]
        with patch.object(self.helpers, "ocr", return_value=boxes):
            with patch.object(self.helpers, "tap") as tap:
                with self.assertRaises(RuntimeError) as cm:
                    self.helpers.tap_icon("Weather", index=2)
                tap.assert_not_called()
        self.assertIn("out of range", str(cm.exception))

    def test_tap_icon_negative_index_rejected(self):
        boxes = [{
            "text": "Weather", "x": 10, "y": 40, "w": 8, "h": 4, "confidence": 1.0,
        }]
        with patch.object(self.helpers, "ocr", return_value=boxes):
            with patch.object(self.helpers, "tap") as tap:
                with self.assertRaises(RuntimeError):
                    self.helpers.tap_icon("Weather", index=-1)
                tap.assert_not_called()


if __name__ == "__main__":
    unittest.main()
