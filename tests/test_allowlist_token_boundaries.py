"""Each allowlist word must be its own argv token.

``adb shell`` joins its arguments into one string that the device splits again.
If several words may arrive inside one token, the number of tokens a key
consumes no longer matches the argv, and the surplus escapes the validators.
"""

from __future__ import annotations

import pytest

from android_agent.bridge import allowlist
from android_agent.bridge.allowlist import CommandDenied


@pytest.mark.parametrize(
    "command",
    [
        # Several key words in one token: the next tokens used to be skipped.
        ["adb", "shell", "dumpsys batterystats", "--reset"],
        ["adb", "shell", "dumpsys package", "--unchecked", "com.example.app"],
        ["adb", "shell", "pm clear", "--unchecked", "com.example.app"],
        ["adb", "shell", "pm list packages", "--unchecked", "x"],
        ["adb", "-s", "SERIAL", "shell", "dumpsys batterystats", "--reset"],
        ["fastboot", "flashing unlock", "unchecked"],
        # The whole command in one token.
        ["adb", "shell", "getprop anything unchecked"],
        ["adb", "shell", "dumpsys batterystats --reset"],
        # Whitespace the device shell would split on, outside the key words.
        ["adb", "shell", "getprop", "ro.product.model\t--unchecked"],
        ["adb", "shell", "dumpsys", "batterystats --reset"],
    ],
)
def test_words_merged_into_one_token_are_denied(command: list[str]) -> None:
    with pytest.raises(CommandDenied):
        allowlist.validate(command)


@pytest.mark.parametrize(
    ("command", "key"),
    [
        (["adb", "shell", "dumpsys", "batterystats"], "adb:shell:dumpsys batterystats"),
        (
            ["adb", "-s", "SERIAL", "shell", "pm", "list", "packages", "-3"],
            "adb:shell:pm list packages",
        ),
        (["fastboot", "flashing", "unlock"], "fastboot:flashing unlock"),
        (["fastboot", "flash", "boot", r"C:\Program Files (x86)\boot.img"], "fastboot:flash"),
    ],
)
def test_one_word_per_token_is_still_allowed(command: list[str], key: str) -> None:
    assert allowlist.validate(command) == key
