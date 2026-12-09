"""A reply should not always finish with an open-ended question or line."""
import asyncio

from core import closing

ASKED = ["It was a quiet day here.", "That makes sense. How was your day?"]


def test_second_question_in_a_row_is_dropped():
    assert closing.trim("The new build sounds like a good fix. Does a timestamp help you feel grounded?", ASKED) == "The new build sounds like a good fix."


def test_an_occasional_question_stays():
    said = "The new build sounds like a good fix. When do you expect it?"
    assert closing.trim(said, ["Good morning.", "I read a poem today."]) == said


def test_template_question_is_dropped_even_the_first_time():
    assert closing.trim("It helps to know you are checking first. Since we are waiting, how does that make you feel?", []) == "It helps to know you are checking first."


def test_open_ended_statements_are_dropped():
    for tail in ("I'll stay ready for whatever comes next.", "Let me know what you think.", "I'm here whenever you want to talk more.", "I look forward to hearing your thoughts!"):
        assert closing.trim(f"The plan looks solid to me. {tail} 😊", []) == "The plan looks solid to me."


def test_offers_and_clarifying_questions_stay():
    for said in ("I found the song you meant. Want me to find a video of it?", "I can do either one of those. Which one do you mean?"):
        assert closing.trim(said, ASKED) == said


def test_a_reply_is_never_emptied():
    for said in ("How are you feeling today?", "Yes. Did he laugh?", "Let me know what you think."):
        assert closing.trim(said, ASKED) == said


def run(pieces, earlier):
    async def gen():
        for p in pieces:
            yield p

    async def collect():
        return [x async for x in closing.stream(gen(), earlier)]
    return asyncio.run(collect())


def test_stream_drops_the_closing_question_and_keeps_the_first_sentence_live():
    out = run(["[joy] The new ", "build looks good. ", "I like it. ", "What do ", "you think?"], ASKED)
    assert out[0] == "[joy] The new "                        # no wait before the first words
    assert "".join(out).strip() == "[joy] The new build looks good. I like it."


def test_stream_passes_an_ordinary_reply_whole():
    pieces = ["Hi. ", "The lights are ", "asleep. ", "All of them."]
    assert "".join(run(pieces, [])) == "".join(pieces)


def test_stream_leaves_code_alone():
    pieces = ["Here it is. ", "```\nx = 1  # why?\n```"]
    assert "".join(run(pieces, ASKED)) == "".join(pieces)


def test_stream_only_ever_cuts_the_last_sentence():
    pieces = ["I hear you. ", "[A note about this moment.] ", "(aside) Still here. ", "What now?"]
    assert "".join(run(pieces, ASKED)).strip() == "I hear you. [A note about this moment.] (aside) Still here."


def test_the_voice_check_question_stays():
    said = "It is a lovely evening. Is that you, Sam?"
    assert closing.trim(said, ASKED) == said
