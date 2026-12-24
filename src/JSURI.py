# pypurs: raw
import re
import urllib.parse

_BAD_PCT = re.compile(r"%(?![0-9A-Fa-f]{2})")


def _has_lone_surrogate(s: str) -> bool:
    for ch in s:
        o = ord(ch)
        if 0xD800 <= o <= 0xDFFF:
            return True
    return False


def _encodeURIComponent(fail, succeed, inp):
    if _has_lone_surrogate(inp):
        return fail(ValueError("URI malformed"))
    try:
        # RFC 3986 unreserved: ALPHA / DIGIT / "-" / "." / "_" / "~"
        return succeed(urllib.parse.quote(inp, safe="-_.~", encoding="utf-8", errors="strict"))
    except Exception as exc:
        return fail(exc)


def _encodeFormURLComponent(fail, succeed, inp):
    if _has_lone_surrogate(inp):
        return fail(ValueError("URI malformed"))
    try:
        encoded = urllib.parse.quote(inp, safe="-_.~", encoding="utf-8", errors="strict")
        return succeed(encoded.replace("%20", "+"))
    except Exception as exc:
        return fail(exc)


def _decodeURIComponent(fail, succeed, inp):
    if _BAD_PCT.search(inp):
        return fail(ValueError("URI malformed"))
    try:
        return succeed(urllib.parse.unquote(inp, encoding="utf-8", errors="strict"))
    except Exception as exc:
        return fail(exc)


def _decodeFormURLComponent(fail, succeed, inp):
    return _decodeURIComponent(fail, succeed, inp.replace("+", " "))


def _encodeURI(fail, succeed, inp):
    if _has_lone_surrogate(inp):
        return fail(ValueError("URI malformed"))
    try:
        return succeed(
            urllib.parse.quote(
                inp, safe="-_.!~*'();/?:@&=+$,#[]", encoding="utf-8", errors="strict"
            )
        )
    except Exception as exc:
        return fail(exc)


def _decodeURI(fail, succeed, inp):
    if _BAD_PCT.search(inp):
        return fail(ValueError("URI malformed"))
    try:
        # decodeURI preserves percent-encoded reserved characters (%23, %24, %26, %2B, %2C, %2F, %3A, %3B, %3D, %3F, %40)
        reserved = {"23", "24", "26", "2B", "2C", "2F", "3A", "3B", "3D", "3F", "40"}
        out = []
        i = 0
        n = len(inp)
        buf = bytearray()
        while i < n:
            if inp[i] == "%":
                hx = inp[i + 1 : i + 3].upper()
                if hx in reserved:
                    if buf:
                        out.append(buf.decode("utf-8", "strict"))
                        buf.clear()
                    out.append(inp[i : i + 3])
                else:
                    buf.append(int(hx, 16))
                i += 3
            else:
                if buf:
                    out.append(buf.decode("utf-8", "strict"))
                    buf.clear()
                out.append(inp[i])
                i += 1
        if buf:
            out.append(buf.decode("utf-8", "strict"))
        return succeed("".join(out))
    except Exception as exc:
        return fail(exc)
