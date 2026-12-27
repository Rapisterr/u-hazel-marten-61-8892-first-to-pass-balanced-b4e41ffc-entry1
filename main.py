"""Balanced brackets checker.

Reads the single input file in /input (<id>.in) and writes one verdict per
line to /output/<id>.out: the lowercase word "true" when the line's brackets
are balanced and properly nested, otherwise "false", each followed by an LF.

Only the six characters ( ) [ ] { } count; every other character is ignored.
A line ends at an LF and nowhere else, so empty lines (including a first or
last empty line) each get their own verdict.

Working at the byte level is exact here: in UTF-8, no byte of a multi-byte
character equals an ASCII bracket or LF, so filtering the raw bytes down to
the six brackets and LF can never invent or lose a bracket, whatever scripts,
emoji, byte-order marks, NULs or separator characters the text holds.
"""

import os

# Bytes kept by the filter: the six brackets plus LF.
_KEEP = b"()[]{}" + bytes([10])
_DELETE = bytes(b for b in range(256) if b not in _KEEP)

# For each opening bracket byte, the closing bracket byte it expects;
# 0 for every byte that opens nothing. A flat table keeps the scan loop to
# one index per byte instead of a dict membership test plus a lookup.
_CLOSER = [0] * 256
_CLOSER[40] = 41  # ( -> )
_CLOSER[91] = 93  # [ -> ]
_CLOSER[123] = 125  # { -> }
_LF = 10


def verdicts(data):
    """Return the output bytes for one whole input file's bytes."""
    filtered = data.translate(None, _DELETE)
    out = bytearray()
    stack = bytearray()  # closing brackets expected, innermost last
    push = stack.append
    bad = False  # current line already known unbalanced
    for byte in filtered:
        if byte == _LF:
            out += b"false\n" if (bad or stack) else b"true\n"
            stack.clear()
            bad = False
        elif bad:
            continue  # verdict settled; only the LF matters now
        elif _CLOSER[byte]:
            push(_CLOSER[byte])
        elif stack and stack[-1] == byte:
            stack.pop()
        else:
            # A closer with nothing open, or kinds crossing: unbalanced.
            bad = True
            stack.clear()
    if data and not data.endswith(b"\n"):
        # The brief promises a trailing LF; if one is missing anyway, the
        # final partial line still gets its verdict rather than none.
        out += b"false\n" if (bad or stack) else b"true\n"
    return bytes(out)


def main():
    # The grader mounts /input and /output as a pair; the relative pair is
    # only for running the program by hand outside the sandbox.
    if os.path.isdir("/input"):
        in_dir, out_dir = "/input", "/output"
    else:
        in_dir, out_dir = "input", "output"
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(verdicts(data))


if __name__ == "__main__":
    main()
