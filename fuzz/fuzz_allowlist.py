"""Coverage-guided fuzzing of the command allowlist, the security boundary.

The Hypothesis tests only generate printable ASCII; this explores any text and
mixes in the real command words, merged and split, to reach the accepting paths.

    uv sync --locked --python 3.12 --group fuzz
    uv run --no-sync python fuzz/fuzz_allowlist.py -max_total_time=60

The oracle reads the key words from the returned key on its own, so it does not
share the matching logic it is checking.
"""

import sys

import atheris

with atheris.instrument_imports():
    from android_agent.bridge import allowlist

_KEYS = [k for table in allowlist._TOOLS.values() for k in table]
_PHRASES = [k.replace("shell:", "shell ") for k in _KEYS]
_WORDS = sorted(
    {w for p in _PHRASES for w in p.split()}
    | {p.removeprefix("shell ") for p in _PHRASES}
    | {"adb", "fastboot", "-s", "-3", "-l", "--reset", "com.example.app", "boot"}
)


def _token(data: atheris.FuzzedDataProvider) -> str:
    if data.ConsumeBool():
        return _WORDS[data.ConsumeIntInRange(0, len(_WORDS) - 1)]
    return data.ConsumeUnicodeNoSurrogates(12)


def _require(condition: bool, message: str, command: list[str]) -> None:
    if not condition:
        raise AssertionError(f"{message}: {command!r}")


def test_one_input(raw: bytes) -> None:
    data = atheris.FuzzedDataProvider(raw)
    tool = ("adb", "fastboot", "other")[data.ConsumeIntInRange(0, 2)]
    command = [tool] + [_token(data) for _ in range(data.ConsumeIntInRange(0, 7))]

    try:
        full_key = allowlist.validate(command)
    except allowlist.CommandDenied:
        return  # rejecting is always a valid outcome

    accepted_tool, key = full_key.split(":", 1)
    _require(accepted_tool == command[0], "key belongs to another tool", command)
    rest = command[1:]
    if len(rest) >= 2 and rest[0] == "-s":
        rest = rest[2:]
    words = key.replace("shell:", "shell ").split()
    _require(rest[: len(words)] == words, "key words are not one per argument", command)
    _require(
        allowlist._ARGS[full_key](rest[len(words) :]),
        "arguments after the key skipped validation",
        command,
    )
    if rest[0] == "shell":
        _require(
            not any(c.isspace() or c in ";&|$`<>" for token in rest[1:] for c in token),
            "device shell would split or interpret an argument",
            command,
        )
    allowlist.risk_for(command)
    allowlist.reversible_for(command)


if __name__ == "__main__":
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()
