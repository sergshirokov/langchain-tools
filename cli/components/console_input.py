"""Reads user lines from stdin (Chat Input analogue)."""


class ConsoleInput:
    """Single-line prompt input."""

    def read_line(self, prompt: str = "> ") -> str:
        return input(prompt)
