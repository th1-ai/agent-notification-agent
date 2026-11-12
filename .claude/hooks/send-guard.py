#!/usr/bin/env python3
"""PreToolUse hook for the Bash tool: block a send command unless AUTONOMY.md allows it.

AUTONOMY.md has exactly one line "Level: <value>", value 0, 1, 2, 3 or PAUSED.
A command that sends email runs only when the value is 3. A missing file, a
missing or repeated line, or an unknown value counts as PAUSED. Every other
command passes to the normal permission flow.
This is a backstop for the rules in SKILL.md, not a security boundary: it
matches the usual shape of a send command, so add the send command of your
own CLI to SEND_TOKENS or MAIL_PROGRAMS if it is not recognised.

Input: the hook JSON on stdin. Exit 0 = no decision. Exit 2 = block.
"""
import json
import os
import re
import shlex
import sys

# A command is a send when one of its words is in this set ...
SEND_TOKENS = {
    "send", "--send", "send-draft", "send_draft", "send-email", "send_email",
    "send-message", "send_message", "sendmail", "sendemail",
}
# ... or ends like an API path or method (".../drafts/send", "drafts.send") ...
SEND_SUFFIX = re.compile(r"[./:]send$")
# ... or the program is a mail sender.
MAIL_PROGRAMS = {"mail", "mailx", "mutt", "msmtp", "sendmail", "swaks"}


def is_send(command):
    try:
        words = shlex.split(command)
    except ValueError:
        words = command.split()
    for word in words:
        low = word.lower()
        if low in SEND_TOKENS or SEND_SUFFIX.search(low):
            return True
        if os.path.basename(low) in MAIL_PROGRAMS:
            return True
    return False


def autonomy(project_dir):
    """Return "0", "1", "2", "3" or "PAUSED". Anything unclear is PAUSED."""
    try:
        with open(os.path.join(project_dir, "AUTONOMY.md"), encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return "PAUSED"
    values = re.findall(r"^Level:[ \t]*(.*?)[ \t]*$", text, re.MULTILINE)
    if len(values) == 1 and values[0] in ("0", "1", "2", "3", "PAUSED"):
        return values[0]
    return "PAUSED"


def main():
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
    except (ValueError, AttributeError):
        print("send-guard: cannot read the hook input, command blocked.", file=sys.stderr)
        return 2
    if data.get("tool_name") != "Bash" or not isinstance(command, str):
        return 0
    if not is_send(command):
        return 0
    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or "."
    level = autonomy(project_dir)
    if level == "3":
        return 0
    print(
        "send-guard: send command blocked, AUTONOMY.md is at Level: %s. Sending needs Level: 3. "
        "Leave the drafts in the mailbox and report this under 'Needs you'." % level,
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
