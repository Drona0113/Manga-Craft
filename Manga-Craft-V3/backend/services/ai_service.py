"""
AI Service
Sends chat messages to an LLM through OpenRouter.

OpenRouter exposes an OpenAI-compatible API, so we reuse the `openai`
library and just point it at OpenRouter's base URL.
"""

import os
import logging
from types import SimpleNamespace
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

logger = logging.getLogger(__name__)

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Chat models, tried in order. If the first is rate-limited (429) or fails,
# the next one is used automatically. All entries here MUST be free
# (`openrouter/free` or a `:free` variant): if a paid model appears in the
# chain, OpenRouter bills your balance whenever it falls back to it.
# Free tier: 20 req/min and 50 req/day (1000/day after buying $10 credits).
# Each agent round counts as one request. Pick models from
# https://openrouter.ai/models?supported_parameters=tools
PRIMARY_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
FALLBACK_MODELS = ["baidu/ernie-5.5-flash-preview:free"]


def get_model_chain() -> list:
    """Return the ordered list of models to try."""
    chain = [PRIMARY_MODEL]
    for model in FALLBACK_MODELS:
        if model not in chain:
            chain.append(model)
    return chain

_client = None

def get_client() -> AsyncOpenAI:
    """Create (once) and return the OpenRouter client."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not set in the environment")
        _client = AsyncOpenAI(base_url=OPENROUTER_BASE_URL, api_key=api_key)
    return _client

async def generate_reply(messages: list, models: list = None) -> str:
    """
    Send a list of chat messages and return the reply text.

    Tries each model in order. If one fails (e.g. rate-limited, error 429),
    the next model in the chain is tried automatically.

    `messages` is a list of dicts like:
        {"role": "system", "content": "..."}
        {"role": "user", "content": "..."}
    """
    client = get_client()
    model_chain = models or get_model_chain()
    last_error = None

    for model in model_chain:
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
            )
            text = response.choices[0].message.content or ""
            if text.strip():
                return text
        except Exception as error:
            logger.warning("Model %s failed, trying next: %s", model, error)
            last_error = error

    raise last_error or RuntimeError("All models failed to respond")

async def complete_with_tools(mesages:list,tools:list,models:list=None):
    """
    One model call that may return tool calls.

    Like generate_reply, but returns the whole assistant message object
    (which holds .content and/or .tool_calls) instead of just the text.
    The agent loop reads .tool_calls from it to decide what to run next.
    """

    client=get_client()
    model_chain=models or get_model_chain()
    last_error=None

    for model in model_chain:
        try:
            response=await client.chat.completions.create(
                model=model,
                messages=mesages,
                temperature=0.7,
                tools=tools,
            )
            return response.choices[0].message
        except Exception as error:
            logger.warning("Model %s (tools) failed, trying next: %s", model, error)
            last_error=error

    raise last_error or RuntimeError("All models failed to respond")


async def stream_reply(messages: list, models: list = None):
    """
    Stream a reply token by token.

    This is an async generator: instead of returning one string, it `yield`s
    small pieces of text as the AI produces them. The caller loops over it:
        async for token in stream_reply(messages):
            ...

    Falls back to the next model only if a model fails before streaming starts.
    """
    client = get_client()
    model_chain = models or get_model_chain()
    last_error = None

    for model in model_chain:
        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                stream=True,
            )
            async for chunk in stream:
                if not chunk.choices:
                    continue
                piece = chunk.choices[0].delta.content
                if piece:
                    yield piece
            return
        except Exception as error:
            logger.warning("Streaming model %s failed, trying next: %s", model, error)
            last_error = error

    raise last_error or RuntimeError("All models failed to respond")


async def stream_model_call(messages: list, tools: list = None, models: list = None):
    """
    Stream ONE model call, yielding events:
      {"type": "token", "content": "..."}          each text piece as it arrives
      {"type": "tool_calls", "tool_calls": [...]}  once, if the model asked for tools
      {"type": "done"}                             once, if it sent plain text only

    Tool calls arrive in pieces, so we accumulate them: the name arrives once,
    the arguments arrive in fragments. `index` tells us which tool call a
    fragment belongs to (the model can request several at once).
    """
    client = get_client()
    model_chain = models or get_model_chain()
    last_error = None

    for model in model_chain:
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": 0.7,
                "stream": True,
            }
            if tools:
                kwargs["tools"] = tools

            stream = await client.chat.completions.create(**kwargs)

            buffer = {}
            async for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta

                if delta.content:
                    yield {"type": "token", "content": delta.content}

                if delta.tool_calls:
                    for part in delta.tool_calls:
                        slot = buffer.setdefault(
                            part.index, {"id": "", "name": "", "arguments": ""}
                        )
                        if part.id:
                            slot["id"] = part.id
                        if part.function:
                            if part.function.name:
                                slot["name"] = part.function.name
                            if part.function.arguments:
                                slot["arguments"] += part.function.arguments

            if buffer:
                tool_calls = [
                    SimpleNamespace(
                        id=slot["id"],
                        function=SimpleNamespace(
                            name=slot["name"], arguments=slot["arguments"]
                        ),
                    )
                    for _, slot in sorted(buffer.items())
                ]
                yield {"type": "tool_calls", "tool_calls": tool_calls}
            else:
                yield {"type": "done"}
            return
        except Exception as error:
            logger.warning("Streaming model %s failed, trying next: %s", model, error)
            last_error = error

    raise last_error or RuntimeError("All models failed to respond")


          
