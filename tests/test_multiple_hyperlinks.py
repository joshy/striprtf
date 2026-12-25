from striprtf.striprtf import rtf_to_text


def _link(url, label):
    return (
        r'{\field{\*\fldinst{HYPERLINK "%s"}}{\fldrslt{\cf1 %s}}}' % (url, label)
    )


def test_two_hyperlinks_on_one_line_keep_both_urls():
    rtf = (
        r"{\rtf1\ansi see "
        + _link("http://a.example", "one")
        + " and "
        + _link("http://b.example", "two")
        + " end}"
    )
    text = rtf_to_text(rtf)
    assert 'one("http://a.example")' in text
    assert 'two("http://b.example")' in text
    assert text.startswith("see ")
    assert text.endswith(" end")


def test_hyperlinks_separated_by_par_keep_both_urls():
    rtf = (
        r"{\rtf1\ansi "
        + _link("http://a.example", "one")
        + r"\par "
        + _link("http://b.example", "two")
        + "}"
    )
    text = rtf_to_text(rtf)
    assert 'one("http://a.example")' in text
    assert 'two("http://b.example")' in text


def test_unmatched_field_does_not_swallow_following_text():
    # The space before "}}" keeps the first field from matching. Its URL must
    # not be extended into the next field.
    rtf = (
        r"{\rtf1\ansi "
        + r'{\field{\*\fldinst{HYPERLINK "http://a.example" }}{\fldrslt{\cf1 one}}}'
        + " and "
        + _link("http://b.example", "two")
        + " end}"
    )
    assert rtf_to_text(rtf) == 'one and two("http://b.example") end'
