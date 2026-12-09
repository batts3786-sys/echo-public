"""Short notes, rules only, that help a small model care about what was asked: the shape requested, an unclear "it", a logic question."""
from __future__ import annotations

import re

NUMW = r"(?:one|two|three|four|five|six|\d)"
BULLETS = re.compile(rf"\b({NUMW})[- ](?:short[- ])?(?:bullets?|bullet points?|points?|steps?|items?|options?|ideas?|reasons?)\b", re.I)
SENTS = re.compile(rf"\b(?:in|with|using|as)\s+(?:exactly\s+|just\s+|only\s+)?({NUMW})\s+(?:short\s+|kind\s+)?sentences?\b|\b({NUMW})\s+(?:kind\s+|short\s+)?sentences?\s+(?:about|on|for|of)\b", re.I)
YESNO = re.compile(r"\b(?:yes or no|yes/no|answer yes or no|say yes or no)\b", re.I)
ONEWORD = re.compile(r"\b(?:in|with)\s+(?:one|a single)\s+word\b", re.I)
NUMBERED = re.compile(r"\b(?:numbered list|list of \w+|in a list|as a list)\b", re.I)
FIRST_THEN = re.compile(r"\b(?:start|begin|open)\s+with\s+(.{3,60}?)(?:[,.]|\s+then\b|\s+and then\b|$)", re.I)


def format_note(text: str) -> str:
    t = text or ""
    asks = []
    if (m := BULLETS.search(t)):
        asks.append(f"{m.group(1).lower()} separate bullet points (a short line each, starting with a dash), not a paragraph")
    if (m := SENTS.search(t)):
        asks.append(f"{(m.group(1) or m.group(2)).lower()} sentence{'s' if (m.group(1) or m.group(2)).lower() != 'one' else ''} for that part")
    if YESNO.search(t):
        asks.append("the word Yes or No first, then my reason")
    if ONEWORD.search(t):
        asks.append("one word")
    if NUMBERED.search(t):
        asks.append("a list")
    if (m := FIRST_THEN.search(t)):
        asks.append(f"starting with {m.group(1).strip()}")
    if not asks:
        return ""
    return "[He asked for a specific shape: " + "; ".join(asks) + ". I give exactly that shape and nothing extra, no added tips or extra paragraphs.]"


ACT = r"(?:send|give|text|email|call|tell|ask|show|bring|pass|forward|hand|mail|get|write to|remind)"
PRON = r"(?:it|them|that|this|those|these|him|her|there|one)"
AMBIG = re.compile(rf"\b{ACT}\s+(?:it|that|this|them|those|these)\s+(?:to|for)\s+(?:him|her|them|me|us)\b|\b{ACT}\s+(?:him|her|them)\s+(?:it|that|this|those|these)\b|"
                   rf"\b{ACT}\s+(?:it|that|this|them)\s+(?:over|there|back|along)\b|^\W*(?:can|could|would|will)\s+you\s+{ACT}\s+(?:it|that|this|them)\b", re.I)

MOVE = re.compile(r"^\W*(?:(?:no|yes|ok|okay|actually|please|hey echo|echo|let'?s|(?:can|could|would|will) (?:you|we))\W+)*"
                  r"(?:move|push|reschedule|shift|bump|postpone|change|switch)\s+(?:it|that|this|them)"
                  r"(?:\s+(?:to|until|till|for|back|up|forward|out)\b[^,;]{0,30})?(?:\s+please)?\W*$", re.I)
MOVE_NOTE = ("[He asks me to move or change 'it' without saying what. Only something said in THIS conversation counts; an old memory that happens to "
             "share a day or a word is not what he means. If this conversation does not make it plain, I do not guess and do not say it is done: "
             "My whole reply is one short question: \"Move what?\" (or \"Change what?\"). I add no guess about which plan it might be.]")


def ambiguous_note(text: str) -> str:
    t = (text or "").strip()
    if MOVE.search(t):
        return MOVE_NOTE
    if len(t.split()) > 18 or not AMBIG.search(t):
        return ""
    if re.search(r"\b[A-Z][a-z]{2,}\b", re.sub(r"^\W*\w+\s+you\b", "", t)):   # a real name or noun phrase is in it
        pass
    return ("[His request only says 'it' and 'him/her/them' without saying which thing or who. If our recent messages make it clear, I use that. "
            "Otherwise I do NOT guess a name: I ask ONE short question, \"Which one, and who should get it?\"]")


LOGIC = re.compile(r"\b(?:using only (?:what|the)|only (?:what|the (?:facts|information)) (?:i|we) (?:tell|told|give|gave|say)|can we conclude|does it follow|must (?:it )?be true|"
                   r"is it (?:certain|necessarily true)|for sure|logically|valid(?:ly)? (?:conclusion|argument)|what follows|can you (?:tell|conclude) for sure)\b", re.I)


def logic_note(text: str) -> str:
    if not LOGIC.search(text or ""):
        return ""
    return ("[This is a logic question. I use ONLY the facts he stated, never facts from outside. 'Some' does not mean 'all'; 'if A then B' does not give 'if B then A'. "
            "If the stated facts do not settle it, I answer No, we can't conclude that, and say in a few words what is missing. I do not reason from what I know about the real world.]")


def note(text: str) -> str:
    parts = [n for n in (format_note(text), ambiguous_note(text), logic_note(text)) if n]
    return "\n\n".join(parts)
