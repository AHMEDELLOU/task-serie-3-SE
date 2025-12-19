from __future__ import annotations

import os
from typing import TypedDict, List, Dict, Any

from langgraph.graph import StateGraph, END
from langchain_community.chat_models import ChatOllama

from agent.tools import get_coordinates, get_current_weather, get_time
from agent.db import get_last_messages, save_message


# ==================== STATE ====================
class AgentState(TypedDict):
    session_id: str
    input: str
    output: str
    messages: List[Dict[str, Any]]


# ==================== PROMPT (AI CLOTHING ONLY) ====================
CLOTHING_SYSTEM_PROMPT = """
You are a professional weather clothing advisor.

You will receive:
- temperature in Celsius
- wind speed in km/h
- city and country (context)

Write ONLY clothing advice as ONE segment (NOT a full weather sentence).

STRICT RULES:
- English only
- 18 to 30 words
- Clothes only (no activities, no sunscreen, no generic talk)
- Must mention: coat OR jacket, thermal OR layered clothing, gloves, and hat OR head protection
- No emojis, no bullet points, no quotes
- Do not invent any numbers or dates
Return only the clothing advice text.
""".strip()


def _llm() -> ChatOllama:
    return ChatOllama(
        model=os.getenv("TS3_MODEL", "phi3"),
        temperature=float(os.getenv("TS3_TEMPERATURE", "0.2")),
    )


def _ai_clothing_advice(llm: ChatOllama, city: str, country: str, temp_c: float, wind_kmh: float) -> str:
    user = (
        f"City: {city}\n"
        f"Country: {country}\n"
        f"Temperature_C: {temp_c}\n"
        f"Wind_kmh: {wind_kmh}\n"
    )

    resp = llm.invoke(
        [
            {"role": "system", "content": CLOTHING_SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ]
    )
    text = getattr(resp, "content", str(resp)).strip().replace("\n", " ")

    # تنظيف بسيط (بدون ما نكسّر "AI"):
    # نحي quotes لو زادهم، ونقص المسافات الزايدة
    text = text.strip().strip('"').strip("'")
    while "  " in text:
        text = text.replace("  ", " ")

    return text


def _format_final_sentence(
    city: str,
    country: str,
    local_date: str,
    local_time: str,
    temp_c: float,
    wind_kmh: float,
    clothing: str,
) -> str:
    # Sentence is built deterministically to prevent hallucinated date/time.
    return (
        f"In {city}, {country}, on {local_date} at {local_time} local time, "
        f"the temperature is {temp_c:.1f} °C with wind at {wind_kmh:.1f} km/h, "
        f"{clothing}."
    )


def _chat_node(state: AgentState) -> AgentState:
    session_id = state["session_id"]
    user_text = state["input"].strip()
    llm = _llm()

    # save user message
    save_message(session_id, "user", user_text)

    # -------- WEATHER REQUEST --------
    if user_text.lower().startswith("weather in"):
        city_query = user_text.replace("weather in", "", 1).strip()

        coords = get_coordinates(city_query)
        weather = get_current_weather(coords["lat"], coords["lon"])
        t = get_time(coords["lat"], coords["lon"])

        city_name = coords["name"]
        country = coords["country"]

        temp_c = float(weather["temperature_c"])
        wind_kmh = float(weather["wind_kmh"])

        local_date = t.get("local_date", "Unknown")
        local_time = t.get("local_time", "Unknown")

        clothing = _ai_clothing_advice(llm, city_name, country, temp_c, wind_kmh)

        output = _format_final_sentence(
            city=city_name,
            country=country,
            local_date=local_date,
            local_time=local_time,
            temp_c=temp_c,
            wind_kmh=wind_kmh,
            clothing=clothing,
        )

        save_message(session_id, "assistant", output)

        state["output"] = output
        state["messages"] = [
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": output},
        ]
        return state

    # -------- NORMAL CHAT --------
    history = get_last_messages(session_id, limit=10)
    messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
    messages += [{"role": r, "content": c} for r, c in history]
    messages.append({"role": "user", "content": user_text})

    resp = llm.invoke(messages)
    output = getattr(resp, "content", str(resp)).strip()

    save_message(session_id, "assistant", output)

    state["output"] = output
    state["messages"] = [
        {"role": "user", "content": user_text},
        {"role": "assistant", "content": output},
    ]
    return state


def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("chat", _chat_node)
    graph.set_entry_point("chat")
    graph.add_edge("chat", END)
    return graph.compile()
