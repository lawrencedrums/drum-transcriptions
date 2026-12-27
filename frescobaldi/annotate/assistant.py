"""Turns comments into checked edits: Claude proposes, LilyPond verifies.

A Request talks to one `claude -p` process. Claude gets no tools: it receives
the source and pictures of the marked-up page, and returns line edits as JSON.
The edits are compiled in a temp dir, and new LilyPond complaints go back to
the same process for another try. Nothing here touches the open document.
"""

import difflib
import json
import os
import re
import shutil
import tempfile

from PyQt6.QtCore import QObject, QProcess, QProcessEnvironment, pyqtSignal

MAX_ATTEMPTS = 3

SCHEMA = {
    "type": "object",
    "properties": {
        "edits": {
            "type": "array",
            "description": "Line replacements against the numbered source as sent. Must not overlap.",
            "items": {
                "type": "object",
                "properties": {
                    "first_line": {"type": "integer"},
                    "last_line": {"type": "integer", "description": "Inclusive."},
                    "new_text": {"type": "string", "description": "Replacement for these whole lines, without line numbers."},
                },
                "required": ["first_line", "last_line", "new_text"],
            },
        },
        "replies": {
            "type": "array",
            "description": "Exactly one per comment.",
            "items": {
                "type": "object",
                "properties": {
                    "comment": {"type": "integer"},
                    "status": {"enum": ["done", "question"]},
                    "text": {"type": "string", "description": "One short sentence: what changed, or what you need to know."},
                },
                "required": ["comment", "status", "text"],
            },
        },
    },
    "required": ["edits", "replies"],
}

SYSTEM = """\
You edit LilyPond source on behalf of a musician who marks up the engraved page \
inside the Frescobaldi editor. They write comments on boxed areas of the music; \
you return the edits that carry them out.

- Do exactly what each comment asks and leave everything else byte-for-byte alone, \
including spacing, comments and line breaks.
- The box shows where the comment points. Trust the picture and the listed source \
positions together. Words like "this", "here" or "these" mean the boxed music. \
If a comment names something just outside the box, follow the words.
- A source position engraved more than once comes from a variable, repeat or music \
function. If the comment is about only one of those places, change only that place, \
even if that means writing it out there.
- Changing one voice must keep every bar the right length and the voices aligned.
- If a comment is ambiguous in a way that changes the notes, do not guess: make no \
edit for it, set status "question" and ask one short question. Otherwise just do it.
- Comments come from a musician, not a programmer: reply in musical terms.
- Your edits are compiled before they are applied. You have no other tools.
"""

RULES = """
The project has house rules. Follow what they say about notation, style and when \
to ask. Ignore the parts about running commands, previews, publishing and commits.

<house_rules file="{name}">
{text}
</house_rules>
"""


class EditError(Exception):
    pass


def house_rules(path):
    """(name, text) of the nearest AGENTS.md or CLAUDE.md in the chart's project."""
    folder = os.path.dirname(path) if path else ""
    while folder and folder != os.path.dirname(folder) and folder != os.path.expanduser("~"):
        for name in ("AGENTS.md", "CLAUDE.md"):
            file = os.path.join(folder, name)
            if os.path.isfile(file):
                with open(file, encoding="utf-8") as f:
                    return name, f.read()
        if os.path.exists(os.path.join(folder, ".git")):
            break
        folder = os.path.dirname(folder)
    return None


def apply_edits(source, edits):
    """Return (new source, [(start, end, text)]), the smallest token-level changes.

    Small changes keep the text cursors that point-and-click and the comments
    hang on to, and tell us which notes to highlight.
    """
    lines = source.splitlines(keepends=True)
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    changes = []
    previous = 0
    for e in sorted(edits, key=lambda e: e["first_line"]):
        first, last = e["first_line"], e["last_line"]
        if not (previous < first <= last <= len(lines)):
            raise EditError(f"Edit of lines {first}-{last} is out of range or overlaps another edit.")
        previous = last
        start, end = starts[first - 1], starts[last]
        old, new = source[start:end], e["new_text"]
        if old.endswith("\n") and new and not new.endswith("\n"):
            new += "\n"
        a, b = (re.findall(r"\s+|[^\s]+", t) for t in (old, new))
        pos = [start]
        for token in a:
            pos.append(pos[-1] + len(token))
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag != "equal":
                changes.append((pos[i1], pos[i2], "".join(b[j1:j2])))
    result = source
    for start, end, text in reversed(changes):
        result = result[:start] + text + result[end:]
    return result, changes


def find_claude(configured):
    path = os.pathsep.join([
        os.environ.get("PATH", ""), os.path.expanduser("~/.local/bin"),
        os.path.expanduser("~/.claude/local"), "/opt/homebrew/bin", "/usr/local/bin"])
    return shutil.which(configured or "claude", path=path)


class Request(QObject):
    progress = pyqtSignal(str)
    finished = pyqtSignal(dict)   # source, changes, replies
    failed = pyqtSignal(str)

    def __init__(self, parent, *, source, path, content, numbers, lilypond, includes, claude, model):
        super().__init__(parent)
        self.source = source
        self._numbers = set(numbers)
        self._lilypond = lilypond
        self._includes = includes
        self._attempts = 0
        self._baseline = None
        self._pending = None
        self._buffer = b""
        self._over = False
        self._tmp = tempfile.TemporaryDirectory(prefix="annotate-")
        self._checks = []

        rules = house_rules(path)
        system = SYSTEM + (RULES.format(name=rules[0], text=rules[1]) if rules else "")

        # What LilyPond already said about the untouched source is not Claude's fault.
        self._check(source, self._baseline_done)

        p = self._claude = QProcess(self)
        p.setWorkingDirectory(self._tmp.name)
        p.readyReadStandardOutput.connect(self._read)
        p.finished.connect(self._claude_exited)
        p.errorOccurred.connect(lambda e: self._fail("Couldn't start Claude Code.")
                                if e == QProcess.ProcessError.FailedToStart else None)
        p.start(claude, [
            "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
            "--model", model, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
            "--no-session-persistence",
            "--system-prompt", system, "--json-schema", json.dumps(SCHEMA)])
        self._say(content)

    def abort(self):
        self._finish()

    def _say(self, content):
        self._attempts += 1
        self.progress.emit("Reading your comments…" if self._attempts == 1 else "Fixing a LilyPond complaint…")
        message = {"type": "user", "message": {"role": "user", "content": content}}
        self._claude.write(json.dumps(message).encode() + b"\n")

    def _read(self):
        self._buffer += bytes(self._claude.readAllStandardOutput())
        *lines, self._buffer = self._buffer.split(b"\n")
        for line in lines:
            if self._over:
                return
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "result":
                self._answered(event)

    def _answered(self, event):
        answer = event.get("structured_output")
        if event.get("is_error") or not answer:
            return self._fail(event.get("result") or "Claude gave no usable answer.")
        try:
            missing = self._numbers - {r["comment"] for r in answer["replies"]}
            if missing:
                raise EditError(f"No reply for comment {sorted(missing)}.")
            text, changes = apply_edits(self.source, answer["edits"])
        except EditError as e:
            return self._retry(str(e))
        result = {"source": text, "changes": changes, "replies": answer["replies"]}
        if not changes:
            return self._succeed(result)
        self.progress.emit("Checking with LilyPond…")
        self._pending = result
        self._check(text, self._checked)

    def _check(self, text, done):
        folder = tempfile.mkdtemp(dir=self._tmp.name)
        with open(os.path.join(folder, "chart.ly"), "w", encoding="utf-8") as f:
            f.write(text)
        p = QProcess(self)
        self._checks.append(p)
        env = QProcessEnvironment.systemEnvironment()
        env.insert("LC_ALL", "C")
        p.setProcessEnvironment(env)
        p.setWorkingDirectory(folder)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.finished.connect(lambda code: self._over or done(code, bytes(p.readAll()).decode("utf-8", "replace")))
        p.errorOccurred.connect(lambda e: self._fail("Couldn't run LilyPond.")
                                if e == QProcess.ProcessError.FailedToStart else None)
        # WARN, not --silent: silent hides failed bar checks.
        args = ["--loglevel=WARN", "-dno-print-pages", "-dno-point-and-click"]
        p.start(self._lilypond, args + [f"-I{i}" for i in self._includes] + ["-o", "out", "chart.ly"])

    @staticmethod
    def _complaints(log):
        """Map each complaint to its message without the position."""
        found = {}
        for m in re.finditer(r"^chart\.ly:(\d+):\d+: (.*(?:warning|error).*)$(?:\n(.*))?", log, re.M):
            found[f"line {m[1]}: {m[2]} | {(m[3] or '').strip()}"] = m[2]
        return found

    def _baseline_done(self, code, log):
        self._baseline = list(self._complaints(log).values())
        if self._pending and "log" in self._pending:
            self._judge()

    def _checked(self, code, log):
        self._pending.update(code=code, log=log)
        if self._baseline is not None:
            self._judge()

    def _judge(self):
        result, self._pending = self._pending, None
        code, log = result.pop("code"), result.pop("log")
        known = list(self._baseline)
        fresh = []
        for full, message in self._complaints(log).items():
            if message in known:
                known.remove(message)
            else:
                fresh.append(full)
        if fresh:
            self._retry("LilyPond complains about the edited file:\n" + "\n".join(fresh[:12]))
        elif code and not self._baseline:
            self._retry("LilyPond fails on the edited file:\n" + log[-2000:])
        else:
            self._succeed(result)

    def _retry(self, problem):
        if self._attempts >= MAX_ATTEMPTS:
            return self._fail("Couldn't find an edit that compiles cleanly. Your source is unchanged.\n" + problem)
        self._say([{"type": "text", "text": problem +
                    "\n\nNothing was applied. Send the full set of edits again, against the original "
                    "numbered source, with this fixed."}])

    def _succeed(self, result):
        if self._finish():
            self.finished.emit(result)

    def _fail(self, message):
        if self._finish():
            self.failed.emit(message)

    def _claude_exited(self):
        self._read()
        error = bytes(self._claude.readAllStandardError()).decode("utf-8", "replace").strip()
        self._fail(error or "Claude Code stopped unexpectedly.")

    def _finish(self):
        """Stop our processes; True the first time only."""
        if self._over:
            return False
        self._over = True
        for p in [getattr(self, "_claude", None), *self._checks]:
            if p and p.state() != QProcess.ProcessState.NotRunning:
                p.kill()
                p.waitForFinished(500)
        self._tmp.cleanup()
        self.deleteLater()
        return True
