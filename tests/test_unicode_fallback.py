import unittest

from striprtf.striprtf import rtf_to_text


HEADER = (
    r"{\rtf1\ansi\ansicpg1252\deff0"
    r"{\fonttbl{\f0\fnil\fcharset0 Arial;}"
    r"{\f1\fnil\fcharset161 Arial Greek;}}\pard\f0"
)


class TestUnicodeFallback(unittest.TestCase):
    def assert_text(self, body, expected):
        self.assertEqual(expected, rtf_to_text(HEADER + body + "}"))

    def test_escaped_symbols_are_skipped(self):
        cases = (
            (r"\uc1\u123\{", "{"),
            (r"\uc1\u125\}", "}"),
            (r"\uc1\u92\\", "\\"),
            (r"\uc1\u160\~", "\u00a0"),
            (r"\uc1\u173\-", "\u00ad"),
            (r"\uc1\u8209\_", "\u2011"),
        )
        for body, expected in cases:
            with self.subTest(body=body):
                self.assert_text(body, expected)

    def test_control_words_are_skipped(self):
        cases = (
            (r"\uc1\u8212\emdash", "\u2014"),
            (r"\uc1\u9\tab", "\t"),
            (r"\uc1\u10\line", "\n"),
            (r"\uc1\u10\par", "\n"),
            (r"\uc1\u8226\bullet", "\u2022"),
            (r"\uc1\u8217\rquote", "\u2019"),
        )
        for body, expected in cases:
            with self.subTest(body=body):
                self.assert_text(body, expected)

    def test_each_fallback_token_counts_once(self):
        for body in (
            r"\uc2\u65\{xB",
            r"\uc2\u65x\}B",
            r"\uc2\u65\{\}B",
            r"\uc2\u65\tab\emdash B",
        ):
            with self.subTest(body=body):
                self.assert_text(body, "AB")

    def test_skipped_font_word_does_not_change_encoding(self):
        self.assert_text(r"\uc1\u65\f1\'e9", "A\u00e9")

    def test_skipped_uc_word_does_not_change_fallback_length(self):
        self.assert_text(r"\uc1\u945\uc0\u946?", "\u03b1\u03b2")

    def test_group_delimiters_end_fallback_skipping(self):
        for body in (r"\uc2\u65{B}C", r"{\uc2\u65}BC"):
            with self.subTest(body=body):
                self.assert_text(body, "ABC")

    def test_fallback_length_is_restored_after_a_group(self):
        self.assert_text(r"\uc1{\uc2\u65??}\u66?", "AB")

    def test_zero_fallback_length_keeps_symbols_and_words(self):
        self.assert_text(r"\uc0\u65\{\}\~\\\tab", "A{}\u00a0\\\t")

    def test_default_fallback_length_is_one(self):
        self.assert_text(r"\u945?B", "\u03b1B")

    def test_mixed_symbol_hex_and_word_fallback(self):
        self.assert_text(r"\uc3\u945\{\'3f\emdash B", "\u03b1B")

    def test_normal_unicode_hex_and_escaped_text(self):
        self.assert_text(r"\uc1\u-21504? Caf\'e9 \{x\}\\", "\uac00 Caf\u00e9 {x}\\")

    def test_escapes_after_fallback_are_kept(self):
        for body in (r"\uc1\u65?\{B\}", r"\uc1\u65\{\{B\}"):
            with self.subTest(body=body):
                self.assert_text(body, "A{B}")
