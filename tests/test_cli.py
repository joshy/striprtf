import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from striprtf.striprtf import main

RTF_DIR = Path.cwd() / "tests" / "rtf"
TEXT_DIR = Path.cwd() / "tests" / "text"


class TestCli(unittest.TestCase):
    def test_main(self):
        argv = ["striprtf", str(RTF_DIR / "hello.rtf")]
        out = StringIO()
        with mock.patch.object(sys, "argv", argv), redirect_stdout(out):
            main()
        with (TEXT_DIR / "hello.txt").open(encoding="utf-8") as expected:
            self.assertEqual(expected.read() + "\n", out.getvalue())
