import time
import unittest

from striprtf.striprtf import rtf_to_text

FIELD = r"{\field{\*\fldinst{"


def link(url, result):
    return FIELD + 'HYPERLINK "' + url + '"}}{' + result + "}}"


class TestHyperlinkFields(unittest.TestCase):
    def convert(self, body):
        return rtf_to_text(r"{\rtf1 " + body + "}")

    def test_links_on_one_line(self):
        body = link("http://a", r"\fldrslt one") + " and " + link("http://b", r"\fldrslt two") + " end"
        self.assertEqual(self.convert(body), 'one("http://a") and two("http://b") end')

    def test_nested_result_group(self):
        body = link("http://a", r"\fldrslt{\ul\cf1 one}") + " end"
        self.assertEqual(self.convert(body), 'one("http://a") end')

    def test_field_switch(self):
        body = FIELD + r'HYPERLINK "http://a" \\o "tip"}}{\fldrslt one}} end'
        self.assertIn('one("http://a" ', self.convert(body))

    def test_line_break_before_the_link_text(self):
        body = link("http://a", "\\fldrslt\none") + " end"
        self.assertEqual(self.convert(body), 'one("http://a") end')

    def test_other_field_before_the_link(self):
        body = FIELD + r"PAGE}}{\fldrslt 7}} " + link("http://a", r"\fldrslt one") + " end"
        self.assertEqual(self.convert(body), '7 one("http://a") end')

    def test_hyperlink_word_outside_of_a_field(self):
        self.assertEqual(self.convert('HYPERLINK "a" b'), 'HYPERLINK "a" b')

    def test_malformed_fields_are_linear(self):
        # each of these took from several seconds to hours with a regex for the whole field
        start = r"{\rtf1 "
        bodies = {
            "no HYPERLINK": (FIELD + "a" * 20) * 10000,
            "no HYPERLINK, closed": (FIELD + "a" * 20 + "}}}") * 10000,
            "url not closed": (FIELD + 'HYPERLINK "a') * 10000,
            "many HYPERLINKs": FIELD * 5000 + 'HYPERLINK "' * 5000,
            "spaces in the result": FIELD + 'HYPERLINK "a"}}{' + " " * 20000,
            "words in the result": FIELD + 'HYPERLINK "a"}}{' + "a " * 20000,
        }
        for name, body in bodies.items():
            with self.subTest(name):
                begin = time.perf_counter()
                rtf_to_text(start + body + "}")
                self.assertLess(time.perf_counter() - begin, 2)


if __name__ == "__main__":
    unittest.main()
