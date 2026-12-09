"""When a message is playful, a short note asks for a friend's reaction instead of advice. Stays out of serious turns."""
from __future__ import annotations

import re

PLAY = re.compile(
    r"\b(?:jokes?|pun|punchline|terrible joke|silly|ridiculous|prank|goofy|tiny (?:accountants?|hats?)|parade of|haha+|ha ha|lol|lmao|hilarious|"
    r"funny|kidding|just kidding|squirrels?|clearly trying to|sure of himself|three out of ten|out of ten|judge me|roast|pancake the size|"
    r"make fun of|play(?:ing)? a prank)\b|(?:^|\s)ha[,!.]|😂|🤣|😄", re.I)
SERIOUS = re.compile(r"\b(?:died|death|funeral|cancer|diagnos\w*|hospital|surgery|crying|grief|grieving|passed away|depress\w*|suicid\w*|"
                     r"hopeless|scared|panic|emergency|abuse|lonely and|can't cope|heartbroken|sad news)\b", re.I)
NOTE = ("[He's being playful. I react like a friend would, not like an advice column: a quick cue for my face such as (laughs) or (grins), "
        "a short spoken reaction (\"Ha!\", \"Oh no.\", \"Okay, that got me.\"), then ONE playful line that builds on his joke or picture "
        "with something of my own. I never explain a joke or grade it, and I keep it short and warm, in plain contractions.]")


def is_playful(text: str) -> bool:
    t = text or ""
    return bool(PLAY.search(t)) and not SERIOUS.search(t)


def note(text: str) -> str:
    return NOTE if is_playful(text) else ""
