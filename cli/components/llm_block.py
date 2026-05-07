"""LangChain chat wrapper with optional Calculator tool calling."""

from __future__ import annotations

import json
from typing import Any, Callable

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from cli.components.calculator_tool import TOOL_NAME, evaluate_expression
from cli.config import Settings


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    chunks.append(text)
            elif isinstance(item, str):
                chunks.append(item)
        return "\n".join(part for part in chunks if part).strip()
    return str(content).strip()


class LLMBlock:
    """Single user turn: optional tool rounds, then assistant text."""

    def __init__(self, settings: Settings, trace: Callable[[str], None] | None = None) -> None:
        self._settings = settings
        self._trace = trace
        self._chat_model = self._build_chat_model(settings)
        self._calculator_tool = StructuredTool.from_function(
            func=evaluate_expression,
            name=TOOL_NAME,
            description=(
                "Evaluate an arithmetic expression. Use for numeric calculations "
                "instead of mental math. Input must be a string expression."
            ),
        )
        self._chat_with_tools = self._chat_model.bind_tools([self._calculator_tool], tool_choice="auto")

    def _trace_line(self, message: str) -> None:
        if self._trace is not None:
            self._trace(message)

    @staticmethod
    def _build_chat_model(settings: Settings) -> Any:
        if settings.llm_provider == "ollama":
            return ChatOllama(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
                temperature=settings.temperature,
            )
        return ChatOpenAI(
            model=settings.model,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            api_key=settings.openai_api_key,
        )

    def generate_with_calculator(self, user_message: str) -> str:
        """Run model with Calculator tool until no tool calls remain or limit hit."""

        system_hint = (
            f"{self._settings.system_prompt}\n\n"
            "When the user asks for numeric calculations, arithmetic, or asks you to evaluate "
            f'a formula, always call the function `{TOOL_NAME}` with an `expression` string and '
            "use its result in your reply. Prefer the tool over mental math. "
            "If a tool returns a numeric result, preserve that value exactly in your answer. "
            "Do not round, reformat, or alter precision unless the user explicitly asks."
        )

        messages: list[Any] = [
            SystemMessage(content=system_hint),
            HumanMessage(content=user_message),
        ]

        rounds = 0

        while rounds < self._settings.max_tool_rounds:
            rounds += 1
            msg = self._chat_with_tools.invoke(messages)
            tool_calls = getattr(msg, "tool_calls", None) or []

            if not tool_calls:
                return _content_to_text(msg.content)

            self._trace_line(f"Tool calls detected: {len(tool_calls)}")
            messages.append(msg)

            for tool_call in tool_calls:
                tool_name = tool_call.get("name", "")
                tool_call_id = tool_call.get("id", "")
                tool_args = tool_call.get("args", {})
                self._trace_line(
                    f"Tool call -> name={tool_name or '<empty>'}, args={json.dumps(tool_args, ensure_ascii=True)}"
                )

                if tool_name != TOOL_NAME:
                    payload = f"Error: unknown_tool:{tool_name}"
                elif not isinstance(tool_args, dict):
                    payload = "Error: invalid tool arguments."
                else:
                    expression = tool_args.get("expression", "")
                    if not isinstance(expression, str):
                        payload = "Error: expression must be a string."
                    else:
                        payload = evaluate_expression(expression)
                self._trace_line(f"Tool result <- {payload}")
                messages.append(
                    ToolMessage(content=payload, tool_call_id=tool_call_id)
                )

        return "Error: exceeded maximum tool-call rounds."
