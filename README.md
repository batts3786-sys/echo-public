# Echo: reply behaviour (public copy)

Echo is a home AI companion that runs on a small local model. This is a small, cleaned copy of the code that shapes how Echo's replies read.
It is not the whole project: personal data, memory, settings, devices and history are not here.

## Newest change: replies no longer always end open

Echo kept finishing with a question, once the same one twice in a row. Telling the model not to was not enough, so a rule now runs on the finished words
(`core/closing.py`, tests in `tests/test_closing.py`).

- `trim(reply, earlier)` is for messages sent whole, such as texts.
- `stream(pieces, earlier)` is for live chat. The first sentence passes at once; later sentences wait only until the next one begins.
  Pieces come out exactly as they went in, because the reply parser depends on where they are split.

Alongside it: a repeated-question filter for texts, and prompt wording that asks for a question only now and then.

## Other files

| File | What it does |
|---|---|
| `core/echoguard.py` | Stops the model repeating the person or its own last reply |
| `core/askcare.py` | Notes that help with requested formats, unclear references and logic questions |
| `core/banter.py` | Lets Echo play along with a joke |

## Run the tests

    python -m pytest -q tests
