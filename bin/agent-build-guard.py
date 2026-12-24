#!/usr/bin/env python3
"""PreToolUse hook shared by Claude Code and agy (Antigravity CLI).

Denies two kinds of shell command:
  1. xcodebuild with DerivedData in a temporary directory (a path inside a git
     checkout is fine, so worktrees under /tmp keep working).
  2. `simctl shutdown all`, which stops simulators other sessions are using.

Reads either tool's JSON on stdin and answers in that tool's format. It prints
nothing when it has no objection, and lets the command through on any error.
It sees only the command line, not what a script runs.
"""
import json
import os
import re
import sys

KEYWORDS = {"if", "then", "else", "elif", "while", "until", "do", "!", "{", "}"}
DECLARE = {"export", "local", "readonly", "declare", "typeset"}
WRAPPERS = {"env", "timeout", "gtimeout", "nohup", "time", "caffeinate", "exec",
            "command", "lockf", "nice", "xcrun", "sudo", "arch", "script"}
SHELLS = {"sh", "bash", "zsh", "fish"}
ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.S)
DERIVED_VARIABLE = re.compile(r"DERIVED_?DATA", re.I)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
VARIABLE = re.compile(r"\$(?:\{([A-Za-z_]\w*)(?::?-([^}]*))?\}|([A-Za-z_]\w*))")

DERIVED_REASON = (
    "Blocked: DerivedData would go to a temporary directory ({path}). Use the "
    "path this project documents (Prism: build/DerivedData in the current "
    "worktree), or omit -derivedDataPath to use Xcode's default. One directory "
    "holds macOS, iOS, Debug, and Release builds; run builds that share it one "
    "after another. See the build rules in the global AGENTS.md."
)
SHUTDOWN_REASON = (
    "Blocked: `simctl shutdown all` would stop simulators other sessions are "
    "using. Shut down only the one you booted: xcrun simctl shutdown <UDID>."
)


def strip_heredocs(text):
    kept, ends = [], []
    for line in text.split("\n"):
        if ends:
            if line.strip() == ends[0]:
                ends.pop(0)
            continue
        kept.append(line)
        ends = [match.group(2) for match in HEREDOC.finditer(line)]
    return "\n".join(kept)


def substitution_end(text, start):
    """Index just past the `)` closing the `$(` at start."""
    depth, i = 0, start + 1
    while i < len(text):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(text)


def split_commands(text):
    """Simple commands as lists of (word, expandable) plus nested $(...) bodies."""
    text = strip_heredocs(text.replace("\\\n", " "))
    commands, words, nested = [], [], []
    word, expand, i = None, True, 0

    def end_word():
        nonlocal word, expand
        if word is not None:
            words.append((word, expand))
        word, expand = None, True

    def end_command():
        nonlocal words
        end_word()
        if words:
            commands.append(words)
        words = []

    while i < len(text):
        c = text[i]
        if text.startswith("$(", i):
            end = substitution_end(text, i)
            nested.append(text[i + 2:end - 1])
            word, i = (word or "") + text[i:end], end
        elif c == "'":
            end = text.find("'", i + 1)
            end = len(text) if end < 0 else end
            body = text[i + 1:end]
            expand = expand and "$" not in body
            word, i = (word or "") + body, end + 1
        elif c == '"':
            word, i = word or "", i + 1
            while i < len(text) and text[i] != '"':
                if text[i] == "\\" and i + 1 < len(text):
                    word, i = word + text[i + 1], i + 2
                elif text.startswith("$(", i):
                    end = substitution_end(text, i)
                    nested.append(text[i + 2:end - 1])
                    word, i = word + text[i:end], end
                else:
                    word, i = word + text[i], i + 1
            i += 1
        elif c == "\\" and i + 1 < len(text):
            word, i = (word or "") + text[i + 1], i + 2
        elif c == "#" and word is None:
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
        elif c in " \t\r":
            end_word()
            i += 1
        elif c in ";&|()\n":
            end_command()
            i += 1
        else:
            word, i = (word or "") + c, i + 1
    end_command()
    return commands, nested


def expand_word(word, expandable, variables):
    if not expandable:
        return word

    def value(match):
        name = match.group(1) or match.group(3)
        if name in variables:
            return variables[name]
        return os.environ.get(name) or match.group(2) or match.group(0)

    for _ in range(3):
        word = VARIABLE.sub(value, word)
    return os.path.expanduser(word)


def is_temporary(path, cwd):
    if "mktemp" in path:
        return True
    if "$" in path or "`" in path:
        return False  # Unknown value: do not guess.
    path = os.path.normpath(os.path.join(cwd, path))
    real = os.path.realpath(path)
    home = os.path.realpath(os.path.expanduser("~"))
    roots = ["/private/tmp", "/private/var/tmp", "/private/var/folders",
             home + "/.gemini", home + "/.claude"]
    if not any(real == root or real.startswith(root + "/") for root in roots):
        return False
    parent = real
    while parent != "/":
        if os.path.exists(os.path.join(parent, ".git")):
            return False
        parent = os.path.dirname(parent)
    return True


def check(text, cwd, variables=None, depth=0):
    if depth > 4:
        return None
    variables = dict(variables or {})
    commands, nested = split_commands(text)
    for body in nested:
        reason = check(body, cwd, variables, depth + 1)
        if reason:
            return reason
    for command in commands:
        words = [expand_word(word, flag, variables) for word, flag in command]
        while words and words[0] in KEYWORDS:
            words.pop(0)
        settings = {}
        while words:
            match = ASSIGNMENT.match(words[0])
            if match:
                settings[match.group(1)] = match.group(2)
            elif words[0] not in DECLARE and words[0] != "env":
                break
            words.pop(0)
        for name, path in settings.items():
            if DERIVED_VARIABLE.search(name) and path and is_temporary(path, cwd):
                return DERIVED_REASON.format(path=path)
        if not words:
            variables.update(settings)
            continue
        name = os.path.basename(words[0])
        if name == "cd" and len(words) > 1:
            cwd = os.path.normpath(os.path.join(cwd, words[-1]))
            continue
        if name == "eval":
            reason = check(" ".join(words[1:]), cwd, variables, depth + 1)
        elif name in SHELLS:
            index = next((i for i, word in enumerate(words)
                          if re.match(r"^-[a-z]*c$", word)), None)
            script = words[index + 1] if index and index + 1 < len(words) else ""
            reason = check(script, cwd, variables, depth + 1)
        else:
            reason = check_words(words, name in WRAPPERS, cwd)
        if reason:
            return reason
    return None


def check_words(words, wrapped, cwd):
    names = [os.path.basename(word) for word in (words if wrapped else words[:1])]
    if "xcodebuild" in names:
        for i, word in enumerate(words):
            path = None
            if word == "-derivedDataPath" and i + 1 < len(words):
                path = words[i + 1]
            elif word.startswith("-derivedDataPath="):
                path = word.split("=", 1)[1]
            if path and is_temporary(path, cwd):
                return DERIVED_REASON.format(path=path)
    if "simctl" in names:
        rest = words[names.index("simctl") + 1:]
        if "shutdown" in rest and "all" in rest[rest.index("shutdown"):]:
            return SHUTDOWN_REASON
    return None


def main():
    raw = sys.stdin.read()
    if not re.search(r"xcodebuild|simctl|DERIVED_?DATA", raw, re.I):
        return
    data = json.loads(raw)
    call = data.get("toolCall")
    if call:
        args = call.get("args") or {}
        command = args.get("CommandLine") or ""
        cwd = args.get("Cwd") or data.get("cwd") or "/"
    else:
        command = (data.get("tool_input") or {}).get("command") or ""
        cwd = data.get("cwd") or "/"
    reason = check(command, cwd)
    if not reason:
        return
    if call:
        print(json.dumps({"decision": "deny", "reason": reason}))
    else:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # A broken guard must not stop work.
        print(f"agent-build-guard: {error}", file=sys.stderr)
