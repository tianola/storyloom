"""Speech-safe numbers: digits a voice would mis-read, spelled out as words.

    python -c "import sys; sys.path.insert(0, 'tools'); from speech_numbers import spell_out_numbers;
                print(spell_out_numbers('125,000 documents, 4,600 people', 'en'))"

A narration line must contain no raw digits: Piper (and Kokoro) read "125,000" as a string of
digit names, not as a number. The script gate (tools/qc_script.py) errors on any digit and quotes
the spelling this module produces, so the writer gets the fix with the finding instead of
guessing it. The narration itself is never rewritten silently: the spelled text lives in the
script, and the request/manifest carry exactly what the script says.

English spells any integer up to 999,999,999, decimals ("3.5" -> "three point five"), percentages
("25%" -> "twenty-five percent") and ordinals ("2nd" -> "second"). Years are cardinals
("2026" -> "two thousand twenty-six"); a writer who wants "twenty twenty-six" writes it by hand.

Greek spells integers up to 999,999 with the forms this episode uses: thousands are feminine
("τέσσερις χιλιάδες"), hundreds neuter ("εξακόσια"), so the result reads right for counts of
feminine nouns such as χιλιάδες and έγγραφα. A number counting a masculine or differently
gendered noun needs the writer to check the gender by hand; the module documents that limit
rather than guessing.
"""
import re

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
         "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
         "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_ORDINAL_WORD = {"one": "first", "two": "second", "three": "third", "five": "fifth",
                 "eight": "eighth", "nine": "ninth", "twelve": "twelfth",
                 "twenty": "twentieth", "thirty": "thirtieth", "forty": "fortieth",
                 "fifty": "fiftieth", "sixty": "sixtieth", "seventy": "seventieth",
                 "eighty": "eightieth", "ninety": "ninetieth",
                 "hundred": "hundredth", "thousand": "thousandth", "million": "millionth"}

# Greek cardinals. Ones are given in the gender the group needs: feminine for the thousands
# group ("τέσσερις χιλιάδες"), neuter for the units group ("εξακόσια", "ένα").
_EL_ONES_F = ["μηδέν", "μία", "δύο", "τρεις", "τέσσερις", "πέντε", "έξι", "εφτά",
              "οκτώ", "εννέα", "δέκα", "έντεκα", "δώδεκα", "δεκατρείς", "δεκατέσσερις",
              "δεκαπέντε", "δεκαέξι", "δεκαεφτά", "δεκαοκτώ", "δεκαεννέα"]
_EL_ONES_N = ["μηδέν", "ένα", "δύο", "τρία", "τέσσερα", "πέντε", "έξι", "εφτά",
              "οκτώ", "εννέα", "δέκα", "έντεκα", "δώδεκα", "δεκατρία", "δεκατέσσερα",
              "δεκαπέντε", "δεκαέξι", "δεκαεφτά", "δεκαοκτώ", "δεκαεννέα"]
_EL_TENS = ["", "", "είκοσι", "τριάντα", "σαράντα", "πενήντα", "εξήντα", "εβδομήντα",
            "ογδόντα", "ενενήντα"]
_EL_HUNDREDS = ["", "εκατόν", "διακόσια", "τριακόσια", "τετρακόσια", "πεντακόσια",
                "εξακόσια", "επτακόσια", "οκτακόσια", "εννιακόσια"]

_DIGITS = re.compile(r"\d+(?:st|nd|rd|th)\b|\d[\d,]*(\.\d+)?%?")  # ordinals first: "1st" must not match as "1"


def _en_under_thousand(n):
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else "")
    return _ONES[n // 100] + " hundred" + (" " + _en_under_thousand(n % 100) if n % 100 else "")


def _en_int(n):
    if n < 1000:
        return _en_under_thousand(n)
    if n < 1_000_000:
        return _en_under_thousand(n // 1000) + " thousand" + (" " + _en_under_thousand(n % 1000) if n % 1000 else "")
    if n < 1_000_000_000:
        return _en_under_thousand(n // 1_000_000) + " million" + (" " + _en_int(n % 1_000_000) if n % 1_000_000 else "")
    raise ValueError(f"number too large to spell: {n}")


def _el_under_thousand(n, ones):
    if n < 20:
        return ones[n]
    if n < 100:
        return _EL_TENS[n // 10] + (" " + ones[n % 10] if n % 10 else "")
    return _EL_HUNDREDS[n // 100] + (" " + _el_under_thousand(n % 100, ones) if n % 100 else "")


def _el_int(n):
    if n < 1000:
        return _el_under_thousand(n, _EL_ONES_N)
    thousands, rest = divmod(n, 1000)
    if thousands == 1:
        head = "χίλια"
    else:
        head = _el_under_thousand(thousands, _EL_ONES_F) + " χιλιάδες"
    return head + (" " + _el_under_thousand(rest, _EL_ONES_N) if rest else "")


def spell_number(token, lang):
    """One digit token spelled out ("125,000" -> "one hundred twenty-five thousand")."""
    if lang not in ("el", "en"):
        raise ValueError(f"unknown language {lang!r}; expected 'el' or 'en'")
    ordinal = re.fullmatch(r"(\d+)(st|nd|rd|th)", token)
    if ordinal:
        if lang == "el":
            raise ValueError("Greek ordinals are inflected; write them by hand")
        words = _en_int(int(ordinal.group(1)))
        tail = re.search(r"([A-Za-z]+)$", words)
        last = tail.group(1)
        return words[:tail.start()] + _ORDINAL_WORD.get(last, last + "th")
    percent = token.endswith("%")
    body = token[:-1] if percent else token
    if "." in body:
        whole, frac = body.split(".", 1)
        spelled = (_el_int(int(whole)) if lang == "el" else _en_int(int(whole)))
        digits = {"en": _ONES, "el": _EL_ONES_N}[lang]
        spelled += " κόμμα " if lang == "el" else " point "
        spelled += " ".join(digits[int(d)] for d in frac)
    else:
        n = int(body.replace(",", ""))
        if n > 999_999_999:
            raise ValueError(f"number too large to spell: {token}")
        spelled = _el_int(n) if lang == "el" else _en_int(n)
    return spelled + (" τοις εκατό" if percent and lang == "el" else " percent" if percent else "")


def spell_out_numbers(text, lang):
    """`text` with every digit token replaced by its spoken form; unchanged text has no digits."""
    if lang not in ("el", "en"):
        raise ValueError(f"unknown language {lang!r}; expected 'el' or 'en'")
    return _DIGITS.sub(lambda m: spell_number(m.group(0), lang), text)


def find_digits(text):
    """[digit tokens] in `text`, in order; [] means the line is speech-safe."""
    return [m.group(0) for m in _DIGITS.finditer(text)]


YEAR = re.compile(r"(?<![\d,.$€£])(1[1-9]|20)(\d\d)(s?)(?![\d,.]\d|\d|%)")


def speak_english(text):
    """The digits of an English line as they are said: 1940s -> nineteen forties, 2009 -> two thousand nine,
    $329 -> three hundred twenty-nine dollars. Digits it cannot say are left for the caller to report."""
    def year(m):
        century, rest, plural = m.group(1), int(m.group(2)), m.group(3)
        if century == "20" and rest < 10:
            said = spell_number(m.group(1) + m.group(2), "en")
        else:
            said = spell_number(century, "en") + (" " + ("oh " if 0 < rest < 10 else "") + spell_number(str(rest), "en") if rest else " hundred")
        return (said[:-1] + "ies" if said.endswith("y") else said + "s") if plural else said

    def number(m):
        if re.search(r"\d[:/]$", text[:m.start()]) or re.match(r"[:/]\d", text[m.end():]):
            return m.group()        # a time, a ratio, a date
        try:
            return spell_number(m.group(), "en")
        except ValueError:
            return m.group()

    text = YEAR.sub(year, text)
    text = re.sub(r"\$(\d+(?:,\d{3})*(?:\.\d+)?)( (?:thousand|million|billion|trillion))?",
                  lambda m: f"{m.group(1)}{m.group(2) or ''} dollar{'' if m.group(1) == '1' and not m.group(2) else 's'}", text)
    return _DIGITS.sub(number, text)
