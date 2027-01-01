import re
import codecs

"""
Taken from https://gist.github.com/gilsondev/7c1d2d753ddb522e7bc22511cfb08676
and modified for better output of tables.
"""

# fmt: off
# control words which specify a "destination".
destinations = frozenset((
    'aftncn','aftnsep','aftnsepc','annotation','atnauthor','atndate','atnicn','atnid',
    'atnparent','atnref','atntime','atrfend','atrfstart','author','background',
    'bkmkend','bkmkstart','blipuid','buptim','category','colorschememapping',
    'colortbl','comment','company','creatim','datafield','datastore','defchp','defpap',
    'do','doccomm','docvar','dptxbxtext','ebcend','ebcstart','factoidname','falt',
    'fchars','ffdeftext','ffentrymcr','ffexitmcr','ffformat','ffhelptext','ffl',
    'ffname','ffstattext','file','filetbl','fldinst','fldtype','fonttbl',
    'fname','fontemb','fontfile','footer','footerf','footerl','footerr',
    'footnote','formfield','ftncn','ftnsep','ftnsepc','g','generator','gridtbl',
    'header','headerf','headerl','headerr','hl','hlfr','hlinkbase','hlloc','hlsrc',
    'hsv','htmltag','info','keycode','keywords','latentstyles','lchars','levelnumbers',
    'leveltext','lfolevel','linkval','list','listlevel','listname','listoverride',
    'listoverridetable','listpicture','liststylename','listtable',
    'lsdlockedexcept','macc','maccPr','mailmerge','maln','malnScr','manager','margPr',
    'mbar','mbarPr','mbaseJc','mbegChr','mborderBox','mborderBoxPr','mbox','mboxPr',
    'mchr','mcount','mctrlPr','md','mdeg','mdegHide','mden','mdiff','mdPr','me',
    'mendChr','meqArr','meqArrPr','mf','mfName','mfPr','mfunc','mfuncPr','mgroupChr',
    'mgroupChrPr','mgrow','mhideBot','mhideLeft','mhideRight','mhideTop','mhtmltag',
    'mlim','mlimloc','mlimlow','mlimlowPr','mlimupp','mlimuppPr','mm','mmaddfieldname',
    'mmath','mmathPict','mmathPr','mmaxdist','mmc','mmcJc','mmconnectstr',
    'mmconnectstrdata','mmcPr','mmcs','mmdatasource','mmheadersource','mmmailsubject',
    'mmodso','mmodsofilter','mmodsofldmpdata','mmodsomappedname','mmodsoname',
    'mmodsorecipdata','mmodsosort','mmodsosrc','mmodsotable','mmodsoudl',
    'mmodsoudldata','mmodsouniquetag','mmPr','mmquery','mmr','mnary','mnaryPr',
    'mnoBreak','mnum','mobjDist','moMath','moMathPara','moMathParaPr','mopEmu',
    'mphant','mphantPr','mplcHide','mpos','mr','mrad','mradPr','mrPr','msepChr',
    'mshow','mshp','msPre','msPrePr','msSub','msSubPr','msSubSup','msSubSupPr','msSup',
    'msSupPr','mstrikeBLTR','mstrikeH','mstrikeTLBR','mstrikeV','msub','msubHide',
    'msup','msupHide','mtransp','mtype','mvertJc','mvfmf','mvfml','mvtof','mvtol',
    'mzeroAsc','mzeroDesc','mzeroWid','nesttableprops','nextfile','nonesttables',
    'objalias','objclass','objdata','object','objname','objsect','objtime','oldcprops',
    'oldpprops','oldsprops','oldtprops','oleclsid','operator','panose','password',
    'passwordhash','pgp','pgptbl','picprop','pict','pn','pnseclvl','pntext','pntxta',
    'pntxtb','printim','private','propname','protend','protstart','protusertbl','pxe',
    'result','revtbl','revtim','rsidtbl','rxe','shp','shpgrp','shpinst',
    'shppict','shprslt','shptxt','sn','sp','staticval','stylesheet','subject','sv',
    'svb','tc','template','themedata','title','txe','ud','upr','userprops',
    'wgrffmtfilter','windowcaption','writereservation','writereservhash','xe','xform',
    'xmlattrname','xmlattrvalue','xmlclose','xmlname','xmlnstbl',
    'xmlopen',
))
# fmt: on
charset_map = {
    0: "cp1252",  # Default
    42: "cp1252",  # Symbol
    77: "mac_roman",  # Mac Roman
    78: "mac_japanese",  # Mac Japanese
    79: "mac_chinesetrad",  # Mac Traditional Chinese
    80: "mac_korean",  # Mac Korean
    81: "mac_arabic",  # Mac Arabic
    82: "mac_hebrew",  # Mac Hebrew
    83: "mac_greek",  # Mac Greek
    84: "mac_cyrillic",  # Mac Cyrillic
    85: "mac_chinesesimp",  # Mac Simplified Chinese
    86: "mac_rumanian",  # Mac Romanian
    87: "mac_ukrainian",  # Mac Ukrainian
    88: "mac_thai",  # Mac Thai
    89: "mac_ce",  # Mac Central European
    128: "cp932",  # Japanese
    129: "cp949",  # Korean
    130: "cp1361",  # Johab (Korean)
    134: "cp936",  # Simplified Chinese (GBK)
    136: "cp950",  # Traditional Chinese (Big5)
    161: "cp1253",  # Greek
    162: "cp1254",  # Turkish
    163: "cp1258",  # Vietnamese
    177: "cp1255",  # Hebrew
    178: "cp1256",  # Arabic
    186: "cp1257",  # Baltic
    204: "cp1251",  # Cyrillic
    222: "cp874",  # Thai
    238: "cp1250",  # Eastern European
    254: "cp437",  # OEM United States
    255: "cp850",  # OEM Multilingual Latin 1
}

# Translation of some special characters.
# and section characters reset formatting
sectionchars = {"par": "\n", "sect": "\n\n", "page": "\n\n"}
specialchars = {
    **{
        "line": "\n",
        "tab": "\t",
        "emdash": "\u2014",
        "endash": "\u2013",
        "emspace": "\u2003",
        "enspace": "\u2002",
        "qmspace": "\u2005",
        "bullet": "\u2022",
        "lquote": "\u2018",
        "rquote": "\u2019",
        "ldblquote": "\u201C",
        "rdblquote": "\u201D",
        "row": "\n",
        "cell": "|",
        "nestcell": "|",
        "~": "\xa0",
        "\n": "\n",
        "\r": "\r",
        "{": "{",
        "}": "}",
        "\\": "\\",
        "-": "\xad",
        "_": "\u2011",
    },
    **sectionchars,
}

PATTERN = re.compile(
    r"\\([a-z]{1,32})(-?\d{1,10})?[ ]?|\\'([0-9a-f]{2})|\\([^a-z])|([{}])|[\r\n]+|(.)",
    re.IGNORECASE,
)

HYPERLINK_FIELD = re.compile(r"\{\\field\{\s*\\\*\\fldinst\{", re.IGNORECASE)
HYPERLINK_WORD = re.compile(r"HYPERLINK", re.IGNORECASE)
# the url with its quotes: everything up to the next brace that is not escaped
HYPERLINK_URL = re.compile(r"\s(\"[^{}\\]*(?:\\[\\{}]?[^{}\\]*)*)")
HYPERLINK_RESULT = re.compile(r"\}\}\s*\{")
WHITESPACE = re.compile(r"\s+")


def _hyperlink_result_end(text, i):
    """
    Return the position after the braces closing the field result whose content starts
    at ``i``, or -1. The link text follows the first whitespace, and it ends at the next
    ``}}`` of the same line. A line break is only accepted inside that whitespace.
    """
    space = WHITESPACE.search(text, i)
    while space:
        end = text.find("}}", space.end())
        if end < 0:
            break
        newline = text.find("\n", space.end(), end)
        if newline < 0:
            return end + 3 if text.startswith("}", end + 2) else end + 2
        if "\n" in space.group():
            break
        space = WHITESPACE.search(text, newline)
    return -1


def append_hyperlink_urls(text):
    """
    Insert the url of each hyperlink field after the field, to get links like
    ``link_text("http://link_dest")``.

    Each part of the text is scanned only once. A single regex for the whole field scans
    the rest of the line again from every field start, and from every whitespace of the
    field result, so a small malformed document could take minutes.
    """
    result = []
    copied = 0  # text[:copied] is already in result
    line_end = -1
    no_link_before = 0  # no hyperlink can start with a field before this position
    field = HYPERLINK_FIELD.search(text)
    while field:
        i = field.end()
        if i > line_end:
            line_end = text.find("\n", i)
            if line_end < 0:
                line_end = len(text)
        if i >= no_link_before:
            # HYPERLINK has to be in the line where the field instruction starts
            word = HYPERLINK_WORD.search(text, i, line_end)
            while word:
                scanned = word.end()
                url = HYPERLINK_URL.match(text, scanned)
                if url:
                    scanned = url.end()
                    if len(url.group(1)) > 1 and url.group(1).endswith('"'):
                        field_result = HYPERLINK_RESULT.match(text, scanned)
                        end = _hyperlink_result_end(text, field_result.end()) if field_result else -1
                        if end >= 0:
                            result.append(text[copied:end])
                            result.append("(" + url.group(1) + ")")
                            copied = i = end
                            break
                word = HYPERLINK_WORD.search(text, scanned, line_end)
            else:
                no_link_before = line_end
        field = HYPERLINK_FIELD.search(text, i)
    result.append(text[copied:])
    return "".join(result)


def remove_pict_groups(rtf_text):
    """
    Remove all \\pict groups with binary data from the RTF text.
    If no binary-encoded \\pict groups are found, return the original text.
    See issue 58
    """
    # Fast check to see if \pict and \bin exist together in the text
    if "\\pict" not in rtf_text or "\\bin" not in rtf_text:
        return rtf_text
    result = []  # Stores the final RTF text without binary-encoded \pict groups
    i = 0
    n = len(rtf_text)
    in_pict = False  # Flag to track if we're inside a \pict group
    binary_length = 0  # Length of binary data to skip

    while i < n:
        if not in_pict and rtf_text.startswith("\\pict", i):
            # Start of a \pict group
            in_pict = True
            i += len("\\pict")  # Skip the \pict keyword
            continue

        if in_pict:
            if rtf_text.startswith("\\bin", i):
                # Extract the length of binary data
                i += len("\\bin")
                length_str = ""
                while i < n and rtf_text[i].isdigit():
                    length_str += rtf_text[i]
                    i += 1
                binary_length = int(length_str)
                # Skip the binary data
                i += binary_length
                continue
            elif rtf_text[i] == "}":
                # End of the \pict group
                in_pict = False
                i += 1  # Skip the closing brace
                continue

        if not in_pict:
            # Append characters outside \pict groups
            result.append(rtf_text[i])

        i += 1  # Move to the next character

    return "".join(result)

FONTTABLE = re.compile(r"\\f(\d+).*?\\fcharset(\d+).*?([^;]+);")
FONTTABLE_START = re.compile(r"{[^{}]*\\fonttbl")
BRACE = re.compile(r"[{}]")


def font_table_group(text):
    """
    Return the ``{\\fonttbl ...}`` group of the RTF text, or "" if there is none.

    The font table regex is expensive to run against a whole document, so it is
    only applied to this slice. See issue 71.
    """
    start = FONTTABLE_START.search(text)
    if not start:
        return ""
    depth = 1
    for brace in BRACE.finditer(text, start.end()):
        depth += 1 if brace.group() == "{" else -1
        if depth == 0:
            return text[start.start() : brace.end()]
    # unbalanced braces, take what is left
    return text[start.start() :]


def rtf_to_text(text, encoding="cp1252", errors="strict"):
    """Converts the rtf text to plain text.

    Parameters
    ----------
    text : str
        The rtf text
    encoding : str
        Input encoding which is ignored if the rtf file contains an explicit codepage directive,
        as it is typically the case. Defaults to `cp1252` encoding as it the most commonly used.
    errors : str
        How to handle encoding errors. Default is "strict", which throws an error. Another
        option is "ignore" which, as the name says, ignores encoding errors.

    Returns
    -------
    str
        the converted rtf text as a python unicode string
    """
    # Preprocess the RTF text to remove \pict groups
    text = remove_pict_groups(text)

    text = append_hyperlink_urls(text)  # gives links like link_text("http://link_dest")
    stack = []
    fonttbl = {}
    default_font = None
    current_font = None
    ignorable = False  # Whether this group (and all inside it) are "ignorable".
    suppress_output = False  # Whether this group (and all inside it) are "ignorable".
    ucskip = 1  # Number of ASCII characters to skip after a unicode character.
    curskip = 0  # Number of ASCII characters left to skip
    hexes = None
    out = ""
    depth = 0  # Current group nesting level
    in_document = False  # Whether the outer document group has been entered

    # Simplified font table regex
    fonttbl_matches = FONTTABLE.findall(font_table_group(text))
    for font_id, fcharset, font_name in fonttbl_matches:
        fonttbl[font_id] = {
            "name": font_name.strip(),
            "charset": fcharset,
            "encoding": charset_map.get(int(fcharset), encoding),
        }
    for match in PATTERN.finditer(text):
        word, arg, _hex, char, brace, tchar = match.groups()
        if hexes and not _hex:
            # Decode accumulated hexes
            out += bytes.fromhex(hexes).decode(
                encoding=fonttbl.get(current_font, {"encoding": encoding}).get(
                    "encoding", encoding
                ),
                errors=errors,
            )
            hexes = None
        if brace:
            curskip = 0
            if brace == "{":
                # Push state
                depth += 1
                in_document = True
                stack.append((ucskip, ignorable, suppress_output, current_font))
            elif brace == "}":
                # Pop state
                depth -= 1
                if stack:
                    ucskip, ignorable, suppress_output, current_font = stack.pop()
                # sample_3.rtf throws an IndexError because of stack being empty.
                # don't know right now how this could happen, so for now this is
                # a ugly hack to prevent it
                else:
                    ucskip = 0
                    ignorable = True
                if in_document and depth <= 0:
                    # The outer document group is closed, anything after it is
                    # out of band and discarded like Word/WordPad do. See issue 69.
                    break
        elif char:  # \x (not a letter)
            curskip = 0
            if char in specialchars:
                if char in sectionchars:
                    current_font = default_font
                if not ignorable:
                    out += specialchars[char]
            elif char == "*":
                ignorable = True
        elif word:  # \foo
            curskip = 0
            if word in destinations:
                ignorable = True
            # http://www.biblioscape.com/rtf15_spec.htm#Heading8
            elif word == "ansicpg":
                encoding = f"cp{arg}"
                try:
                    codecs.lookup(encoding)
                except LookupError:
                    encoding = "utf8"
            if ignorable or suppress_output:
                pass
            elif word in specialchars:
                out += specialchars[word]
            elif word == "uc":
                ucskip = int(arg)
            elif word == "u":
                # because of https://github.com/joshy/striprtf/issues/6
                if arg is None:
                    curskip = ucskip
                else:
                    c = int(arg)
                    if c < 0:
                        c += 0x10000
                    out += chr(c)
                    curskip = ucskip
            elif word == "f":
                current_font = arg
            elif word == "deff":
                default_font = arg
            elif word == "fonttbl":
                suppress_output = True
            elif word == "colortbl":
                suppress_output = True

        elif _hex:  # \'xx
            if curskip > 0:
                curskip -= 1
            elif not ignorable:
                # Accumulate hex characters to decode later
                if not hexes:
                    hexes = _hex
                else:
                    hexes += _hex
        elif tchar:
            if curskip > 0:
                curskip -= 1
            elif not ignorable and not suppress_output:
                out += tchar

    return out
