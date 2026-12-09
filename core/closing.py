"""A reply should not always finish with an open-ended question or line.
Only the LAST sentence of a reply can be dropped, never the whole reply:
  * a line that only keeps the talk open ("Let me know what you think.") goes;
  * a closing question goes when it is the template kind, or when one of the last two replies already ended on a question;
  * offers, safety check-ins and "which do you mean?" stay, because the answer to them does something.
"""
from __future__ import annotations

import re
from typing import AsyncIterator

# one rule for where a sentence starts, used by trim() and stream() alike, so both cut at the same place
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[\w\"'“‘(\[])")
FILLER = re.compile(r"^(?:(?:and|so|but)\s+)?(?:please\s+)?(?:let me know\b|just let me know\b|feel free to\b|"
                    r"i(?:['’]ll| will)\s+(?:just\s+)?(?:stay|be)\s+(?:ready|here|around)\b|i(?:['’]m| am)\s+(?:always\s+)?(?:here|ready)\s+(?:whenever|if|when|to)\b|"
                    r"(?:i(?:['’]m| am)\s+)?(?:i\s+)?look(?:ing)?\s+forward\s+to\b|i(?:['’]d| would)\s+love\s+to\s+hear\b)", re.I)
TEMPLATE = re.compile(r"^since\s|\bmakes?\s+you\s+feel\b", re.I)
KEEP = re.compile(r"\b(?:want me to|would you like me to|shall i|should i|do you mean|which (?:one )?do you|is that you|safe|hurt(?:ing)?|are you (?:ok|okay|all right|alright))\b", re.I)
# he asked to be asked: leave the reply alone
WANTED = re.compile(r"\b(?:ask me|quiz|interview me|riddles?|trivia|(?:20|twenty) questions)\b", re.I)


def _bare(s: str) -> str:
    """A sentence without face cues, a leading "Echo:" or trailing emoji."""
    s = re.sub(r"\[[^\]]{0,40}\]|^\s*echo\s*:", " ", s, flags=re.I).strip()
    return re.sub(r"[^\w.!?\"'”’)]+$", "", s)


def _asks(s: str) -> bool:
    return _bare(s).rstrip("\"'”’) ").endswith("?")


def mine(lines: list[str]) -> list[str]:
    """Echo's own lines from a text thread."""
    return [t for t in lines if t.startswith("Echo:")]


def trim(reply: str, earlier: list[str]) -> str:
    parts = [p for p in SPLIT.split((reply or "").strip()) if p]
    while len(parts) > 1 and not _bare(parts[-1]):      # an emoji on its own belongs to the sentence before it
        tail = parts.pop()
        parts[-1] += " " + tail
    if len(parts) < 2 or "```" in reply:
        return reply
    last = _bare(parts[-1])
    asked_lately = any(_asks(t) for t in earlier[-2:])
    drop = not KEEP.search(last) and (bool(FILLER.search(last)) or (_asks(last) and (asked_lately or bool(TEMPLATE.search(last)))))
    rest = " ".join(parts[:-1]).strip()
    return rest if drop and len(_bare(rest)) >= 12 else reply


async def stream(pieces: AsyncIterator[str], earlier: list[str]) -> AsyncIterator[str]:
    """The same rule on a reply as it is written. The first sentence passes at once; each later one waits only until the next begins.
    Pieces come out exactly as they came in, only later: the reply parser (core/schema.py) depends on where they are split."""
    text, sent, held = "", 0, []          # everything received; how much of it has been passed on; the pieces still waiting
    async for piece in pieces:
        text += piece
        held.append(piece)
        first = re.search(r"[.!?]", text)
        ends = [m.end() for m in SPLIT.finditer(text)]
        upto = len(text) if "```" in text or not first else max(first.end(), ends[-1] if ends else 0)
        while held and (sent + len(held[0]) <= upto or sent < first_end(text)):
            sent += len(held[0])
            yield held.pop(0)
    if not held:
        return
    cut = [m.end() for m in SPLIT.finditer(text)]
    keep = len(text) if trim(text, earlier) == text else (cut[-1] if cut else len(text))          # all but the last sentence
    for piece in held:
        if sent >= keep:
            return
        yield piece[: keep - sent]
        sent += len(piece)


def first_end(text: str) -> int:
    """Where the first sentence ends (its pieces never wait)."""
    m = re.search(r"[.!?]", text)
    return m.end() if m else len(text)
