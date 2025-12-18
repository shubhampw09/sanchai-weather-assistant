from __future__ import annotations

"""LLM + tool agent wrapper.

This project supports multiple LangChain/LangGraph versions.
Some LangChain 1.x releases no longer export AgentExecutor from `langchain.agents`,
so we keep imports inside functions with fallbacks.
"""

from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

from app.core.config import OPENROUTER_API_KEY, OPENROUTER_MODEL, APP_NAME, APP_URL
from app.tools.weather import fetch_weather


@tool("get_weather")
def get_weather(city: str) -> str:
    """Get current weather for a city (temperature, wind, conditions)."""
    return fetch_weather(city)


def _make_llm() -> ChatOpenAI:
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.strip() in {"", "your_openrouter_api_key_here"}:
        raise RuntimeError(
            "OPENROUTER_API_KEY is missing/invalid. Set it in backend/.env (OPENROUTER_API_KEY=...)"
        )

    # OpenRouter is OpenAI-compatible. Set base_url + headers.
    return ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        default_headers={
            "HTTP-Referer": APP_URL,
            "X-Title": APP_NAME,
        },
        temperature=0.2,
    )


def _extract_text(result: Any) -> str:
    """Normalize outputs from different agent executors."""
    if isinstance(result, dict):
        msgs = result.get("messages")
        if isinstance(msgs, list) and msgs:
            last = msgs[-1]
            if hasattr(last, "content"):
                return str(last.content)
            if isinstance(last, tuple) and len(last) == 2:
                return str(last[1])
        if "output" in result:
            return str(result.get("output") or "")
        if "final" in result:
            return str(result.get("final") or "")
    return str(result)


def run_agent(user_message: str) -> str:
    """Run the LLM agent.

    Preference order:
      1) LangGraph prebuilt ReAct agent (stable across newer stacks)
      2) LangChain AgentExecutor + create_openai_tools_agent (older stacks)
    """
    llm = _make_llm()
    tools = [get_weather]

    # 1) Prefer LangGraph (installed via requirements)
    try:
        from langgraph.prebuilt import create_react_agent  # type: ignore

        agent = create_react_agent(llm, tools)
        out = agent.invoke({"messages": [("user", user_message)]})
        return _extract_text(out).strip()
    except Exception:
        pass

    # 2) Fallback: LangChain AgentExecutor (imports differ by version)
    try:
        try:
            from langchain.agents import AgentExecutor, create_openai_tools_agent  # type: ignore
        except Exception:
            from langchain.agents.agent import AgentExecutor  # type: ignore
            try:
                from langchain.agents import create_openai_tools_agent  # type: ignore
            except Exception:
                from langchain.agents.openai_tools import create_openai_tools_agent  # type: ignore

        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful assistant. "
                    "If the user asks about weather for a city, use the get_weather tool. "
                    "Answer concisely with the current temperature and conditions.",
                ),
                ("user", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        agent = create_openai_tools_agent(llm, tools, prompt)
        executor = AgentExecutor(agent=agent, tools=tools, verbose=False)
        result = executor.invoke({"input": user_message})
        return _extract_text(result).strip()
    except Exception as e:
        raise RuntimeError(f"Failed to run agent: {e}") from e
