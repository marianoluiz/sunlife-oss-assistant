import logging
import textwrap
import time

from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

from ui.state import AssistantState

logger = logging.getLogger(__name__)

_STATUS_LABELS = {
    "listening": 'LISTENING - say "Hey Pixie"',
    "recording": "RECORDING...",
    "transcribing": "TRANSCRIBING...",
    "thinking": "THINKING...",
    "speaking": "SPEAKING...",
}

_STATUS_STYLE = {
    "listening": "green",
    "recording": "yellow",
    "transcribing": "cyan",
    "thinking": "magenta",
    "speaking": "blue",
}


class TerminalUI:
    def __init__(self, state: AssistantState) -> None:
        self.state = state
        self.console = Console()
        # Legacy Windows cmd can't encode the unicode face — fall back to ASCII
        self.legacy = self.console.legacy_windows

    def run(self) -> None:
        with Live(self._render(0), console=self.console, refresh_per_second=10) as live:
            tick = 0
            while self.state.running:
                live.update(self._render(tick))
                tick += 1
                time.sleep(0.1)

    def _face(self, tick: int) -> str:
        # Cat ASCII face that reacts to the current assistant state
        if self.legacy:
            alert_eye, cat_mouth, dot = "@", "w", "."
        else:
            alert_eye, cat_mouth, dot = "\u25cf", "\u1d55", "\u00b7"  # ● ᵕ ·
        status = self.state.get_status()

        if status == "thinking":
            eye, mouth, bubble = "-", dot, dot * (1 + tick % 3)
        elif status in ("recording", "transcribing"):
            eye, mouth, bubble = alert_eye, cat_mouth, ""
        elif status == "speaking":
            mouth = "o" if tick % 2 == 0 else cat_mouth  # open/closed mouth flap
            eye, bubble = "=", ""
        else:
            eye, mouth, bubble = "=", cat_mouth, ""

        lines = [
            "    /\\     /\\",
            "   /  \\___/  \\",
            f"  (   {eye} {mouth} {eye}   )",
            "   )         (",
            "  (           )",
            f" (__(_______)__)  {bubble:<3}",
        ]
        width = max(len(line) for line in lines)
        return "\n".join(line.ljust(width) for line in lines)

    def _render(self, tick: int) -> Group:
        status = self.state.get_status()
        face_panel = Panel(
            Group(
                Align.center(Text(self._face(tick), style="bold cyan")),
                Align.center(self._status_line(status)),
            ),
            title="Pixie",
            border_style="cyan",
        )

        entries = self.state.get_conversation()
        chat_panel = self._chat_panel(entries)

        log_text = "\n".join(self.state.get_logs()[-8:])
        if log_text:
            return Group(face_panel, chat_panel, Panel(log_text, title="Log", border_style="dim"))
        return Group(face_panel, chat_panel)

    @staticmethod
    def _wrap(text: str, width: int) -> list[str]:
        # Wrap to the panel's content width, preserving blank lines between paragraphs
        lines = []
        for para in text.split("\n"):
            if not para.strip():
                lines.append("")
            else:
                lines.extend(textwrap.wrap(para, width) or [""])
        return lines

    def _chat_panel(self, entries: list[dict]) -> Panel:
        if not entries:
            return Panel('(no conversation yet - say "Hey Pixie")', title="Conversation", border_style="blue")

        # Budget chat rows from terminal height so the newest messages never get clipped
        face_rows = 9
        log_rows = 10 if self.state.get_logs() else 0
        budget = max(6, self.console.size.height - face_rows - log_rows - 3)
        # Reserve 7 chars for the label/indent so wrapped lines never exceed the panel's inner width
        width = max(20, self.console.size.width - 4 - 7)

        wrapped = [(e["role"], self._wrap(e["text"], width)) for e in entries]

        # Drop oldest messages until the panel fits
        skipped = 0
        while len(wrapped) > 1 and sum(
            len(lines) + (1 if role == "assistant" and i < len(wrapped) - 1 else 0)
            for i, (role, lines) in enumerate(wrapped)
        ) > budget:
            wrapped.pop(0)
            skipped += 1

        renderables: list[Text] = []
        if skipped:
            noun = "message" if skipped == 1 else "messages"
            renderables.append(Text(f"\u00b7 \u00b7 \u00b7 {skipped} earlier {noun} \u00b7 \u00b7 \u00b7", style="dim italic"))

        for i, (role, lines) in enumerate(wrapped):
            label = "You:   " if role == "user" else "Pixie: "
            style = "bold yellow" if role == "user" else "bold cyan"
            first = Text(label, style=style)
            first.append(lines[0])
            renderables.append(first)
            indent = " " * len(label)
            for extra in lines[1:]:
                renderables.append(Text(indent + extra, style=style))
            if role == "assistant" and i < len(wrapped) - 1:
                renderables.append(Text(""))  # blank gap between turns

        return Panel(Group(*renderables), title="Conversation", border_style="blue")

    def _status_line(self, status: str) -> Text:
        label = _STATUS_LABELS.get(status, status.upper())
        return Text(f"  {label}", style=f"bold {_STATUS_STYLE.get(status, 'white')}")
