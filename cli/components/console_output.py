"""Console presentation and lightweight tracing (Chat Output analogue)."""

from __future__ import annotations

import sys


class ConsoleOutput:
    """Writes assistant text to stdout and trace messages to stderr."""

    def print_welcome(self) -> None:
        sys.stdout.write(
            "\n"
            "Langflow Cursor CLI — single-turn chat (no history yet).\n"
            "Type your message and press Enter to send.\n"
            'Type exit or quit on a line by itself to stop.\n'
            "Trace lines are prefixed with [trace] on stderr.\n\n",
        )

    def trace(self, message: str) -> None:
        sys.stderr.write(f"[trace] {message}\n")
        sys.stderr.flush()

    def print_response(self, text: str) -> None:
        sys.stdout.write("\n")
        sys.stdout.write(text)
        sys.stdout.write("\n\n")
        sys.stdout.flush()
