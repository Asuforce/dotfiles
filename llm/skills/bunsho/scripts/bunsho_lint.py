#!/usr/bin/env python3
"""Flag mechanical problems in Japanese prose, and facts a rewrite added or lost.

  bunsho_lint.py check FILE [--spaces]   list candidate problems as line:kind:excerpt;
                                         --spaces also flags a space between
                                         Japanese and a Latin word or number
  bunsho_lint.py diff OLD NEW    numbers and Latin words found in only one side

Findings are candidates for a human or agent to judge, not errors. Code blocks,
inline code, URLs and lines without Japanese are skipped. Exit status is always 0.
"""
import re
import sys
import unicodedata

JA = r"[぀-ヿ㐀-鿿]"
LONG_SENTENCE = 80
MAX_COMMAS = 3

# Set phrases that carry no information in a document.
FILLER = [
    "重要なのは", "ポイントは", "結論から言うと", "結論から言えば", "端的に言えば", "端的に言うと",
    "言うまでもなく", "いかがでしたか", "と言えるでしょう", "と言っても過言ではありません",
    "について解説します", "について見ていきましょう", "を深掘り", "に寄り添", "シームレスに",
    "することができます", "することができる", "を行います", "を行う",
]
# Verbs that are usually metaphors in technical or business prose.
FIGURATIVE = ["刺さる", "刺さら", "回す", "回して", "沼る", "沼っ", "爆速", "殴", "溶け", "溶かす", "効いて", "壊れ", "生き返"]
CONTRAST = re.compile(r"ではなく[、,]|のではありません。|ではない。むしろ")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅]")
DASH = re.compile("[—―─]{1,}")
SPACE = re.compile(rf"({JA}) ([A-Za-z0-9])|([A-Za-z0-9]) ({JA})")


def strip_code(lines):
    """Blank out fenced blocks, inline code and URLs, keeping line numbers."""
    fence = False
    for line in lines:
        if line.lstrip().startswith("```"):
            fence = not fence
            yield ""
            continue
        if fence:
            yield ""
            continue
        line = re.sub(r"`[^`]*`", "⁣", line)
        yield re.sub(r"https?://\S+", "⁣", line)


def sentences(text):
    return [s for s in re.split(r"(?<=[。！？])", text) if s.strip()]


def check(path, spaces=False):
    with open(path, encoding="utf-8") as f:
        raw = f.read().splitlines()
    out = []
    endings = []
    for no, line in enumerate(strip_code(raw), 1):
        body = line.strip()
        if not body:
            endings = []
            continue
        if not re.search(JA, body):
            continue
        add = lambda kind, text: out.append(f"{path}:{no}:{kind}: {text.strip()[:60]}")
        if EMOJI.search(body):
            add("emoji", body)
        if DASH.search(body):
            add("dash", body)
        if re.search(rf"{JA}[:：]\s*$", body):
            add("colon-at-end", body)
        for m in SPACE.finditer(body) if spaces else ():
            add("space-between-ja-and-latin", body[max(0, m.start() - 8):m.end() + 8])
        if body.count("**") >= 4:
            add("bold", body)
        for word in FILLER:
            if word in body:
                add(f"filler({word})", body)
        for word in FIGURATIVE:
            if word in body:
                add(f"figurative({word})", body)
        if CONTRAST.search(body):
            add("negate-then-assert", body)
        for s in sentences(body.lstrip("-*0123456789. ")):
            plain = s.strip()
            if len(plain) > LONG_SENTENCE:
                add(f"long-sentence({len(plain)})", plain)
            # Commas inside （…） or 「…」 list items rather than split the sentence.
            commas = re.sub(r"（[^）]*）|「[^」]*」", "", plain).count("、")
            if commas > MAX_COMMAS:
                add(f"commas({commas})", plain)
            if plain.endswith("。"):
                # Four characters tell 行います from なります; two would flag
                # every run of です/ます sentences.
                endings.append(re.sub(r"[。\s]", "", plain)[-4:])
                if len(endings) >= 3 and len(set(endings[-3:])) == 1 \
                        and (len(endings) == 3 or endings[-4] != endings[-1]):
                    add(f"same-ending-x3({endings[-1]})", plain)
    print("\n".join(out) if out else "no findings")


def tokens(path):
    with open(path, encoding="utf-8") as f:
        text = unicodedata.normalize("NFKC", f.read())
    numbers = set(re.findall(r"\d+(?:[.,]\d+)*%?", text))
    words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9_.-]{2,}", text))
    return numbers, words


def diff(old, new):
    old_n, old_w = tokens(old)
    new_n, new_w = tokens(new)
    rows = [
        ("added numbers", sorted(new_n - old_n)),
        ("lost numbers", sorted(old_n - new_n)),
        ("added words", sorted(new_w - old_w)),
        ("lost words", sorted(old_w - new_w)),
    ]
    for label, items in rows:
        print(f"{label}: {', '.join(items) if items else '-'}")


def main(argv):
    if len(argv) in (3, 4) and argv[1] == "check" and argv[3:] in ([], ["--spaces"]):
        check(argv[2], spaces=len(argv) == 4)
    elif len(argv) == 4 and argv[1] == "diff":
        diff(argv[2], argv[3])
    else:
        print(__doc__.strip(), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv)
