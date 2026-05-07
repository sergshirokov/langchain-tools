# LangChain Tools CLI

Небольшой учебный CLI-ассистент на Python с поддержкой tool-calling (калькулятор) через LangChain.

Поддерживаются два backend-провайдера:
- `openai` (через `ChatOpenAI`)
- `ollama` (локальная модель через `ChatOllama`)

## Требования

- Windows 10/11 (примеры ниже для PowerShell)
- Python 3.11+
- Для режима `openai`: API-ключ OpenAI
- Для режима `ollama`: локально запущенный Ollama и загруженная модель

## Установка

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Конфигурация

Скопируйте `.env.example` в `.env` и заполните значения.

Основные переменные:

- `LLM_PROVIDER` — `openai` или `ollama`
- `OPENAI_API_KEY` — обязателен только для `LLM_PROVIDER=openai`
- `MODEL` — модель OpenAI (например `gpt-4o-mini`)
- `OLLAMA_BASE_URL` — обычно `http://localhost:11434`
- `OLLAMA_MODEL` — например `llama3.1:8b`
- `TEMPERATURE` — температура генерации
- `MAX_TOKENS` — лимит токенов для OpenAI
- `MAX_TOOL_ROUNDS` — максимум раундов tool-calling за один запрос
- `SYSTEM_PROMPT` — опциональный системный промпт

## Запуск CLI

```powershell
python -m cli.main
```

Команды выхода:
- `exit`
- `quit`

## Структура проекта

- `cli/main.py` — интерактивный цикл CLI
- `cli/config.py` — загрузка конфигурации из `.env`
- `cli/components/llm_block.py` — LangChain-обертка и tool-calling цикл
- `cli/components/calculator_tool.py` — безопасный арифметический tool (AST, без `eval`)

## Примечание

Проект ориентирован на учебные сценарии и локальные эксперименты с агентным поведением и инструментами.

