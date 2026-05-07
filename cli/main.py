"""Interactive CLI: stdin loop + OpenAI chat (tools later)."""

from __future__ import annotations

import sys
from pathlib import Path

# Debugging / "Run Python File" on `cli/main.py` leaves `__package__` unset; imports need repo root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli.components.console_input import ConsoleInput
from cli.components.console_output import ConsoleOutput
from cli.components.llm_block import LLMBlock
from cli.config import load_settings


def main() -> None:
    try:
        settings = load_settings()
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)

    output = ConsoleOutput()
    reader = ConsoleInput()
    llm = LLMBlock(settings, trace=output.trace)

    output.print_welcome()

    while True:
        try:
            raw = reader.read_line()
        except EOFError:
            output.trace("EOF — exiting.")
            break

        line = raw.strip()
        if line.lower() in ("exit", "quit"):
            output.trace("Goodbye.")
            break
        if not line:
            output.trace("Skipping empty line.")
            continue

        active_model = settings.ollama_model if settings.llm_provider == "ollama" else settings.model
        output.trace(
            f"Provider={settings.llm_provider}, model={active_model}, sending user message ({len(line)} chars)..."
        )
        try:
            reply = llm.generate_with_calculator(line)
        except Exception as e:
            output.trace(f"LLM error: {e!s}")
            continue
        output.trace("Reply received.")
        output.print_response(reply)


if __name__ == "__main__":
    main()
