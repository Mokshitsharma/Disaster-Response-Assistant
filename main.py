import json
import os

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

import assistant
import feeds
import guidance

st.set_page_config(page_title="Disaster Response Assistant", page_icon="🚨", layout="wide")
COLOURS = {"Critical": "#b91c1c", "High": "#ea580c", "Medium": "#eab308", "Low": "#2563eb"}
BADGES = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🔵"}


@st.cache_data(ttl=600, show_spinner="Getting live events")
def live_events():
    return feeds.current_events()


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def find_place(name: str):
    return feeds.find_place(name)


events, failed = live_events()
history = st.session_state.setdefault("history", [])

st.title("🚨 Disaster Response Assistant")
if failed:
    st.warning(f"No answer from {' and '.join(failed)}. " + ("The list below may be incomplete." if events else "Safety steps still work. Check gdacs.org for events."))

with st.sidebar:
    language = guidance.LANGUAGES[st.radio("Language of the safety steps", list(guidance.LANGUAGES), horizontal=True)]
    st.subheader("Emergency numbers")
    for country, number in guidance.CONTACTS:
        st.markdown(f"{country}: **{number}**")
    st.divider()
    st.caption("Events: GDACS and USGS, refreshed every 10 minutes.")
    st.caption(f"Answers: Claude ({assistant.MODEL}) with web search." if os.getenv("ANTHROPIC_API_KEY") else "Answers: built-in safety steps. Add ANTHROPIC_API_KEY for AI answers.")
    if history:
        st.download_button("Download the chat", json.dumps(history, ensure_ascii=False, indent=2), "chat.json", "application/json")
        if st.button("Clear the chat"):
            history.clear()
            st.rerun()

chat_tab, live_tab, steps_tab = st.tabs(["💬 Ask", f"🌍 Live events ({len(events)})", "📋 Safety steps"])

with chat_tab:
    quick = {
        "What is happening now?": "What disasters are active right now?", "Emergency kit": "What should I have in my emergency kit?",
        "Earthquake": "What should I do during an earthquake?", "Evacuation plan": "Help me make an evacuation plan",
    }
    asked = None
    for column, (label, text) in zip(st.columns(len(quick)), quick.items()):
        if column.button(label, width="stretch"):
            asked = text
    asked = st.chat_input("Ask about a disaster, an alert or how to prepare", max_chars=2000) or asked
    for message in history:
        st.chat_message(message["role"]).markdown(message["content"])
    if asked:
        history.append({"role": "user", "content": asked})
        st.chat_message("user").markdown(asked)
        with st.chat_message("assistant"), st.spinner("Checking"):
            reply = assistant.answer(history, events, language)
            st.markdown(reply)
        history.append({"role": "assistant", "content": reply})

with live_tab:
    for column, level in zip(st.columns(4), feeds.LEVELS):
        column.metric(f"{BADGES[level]} {level}", sum(e.level == level for e in events))
    a, b = st.columns(2)
    kinds = a.multiselect("Kind", sorted({e.kind for e in events}), placeholder="All kinds")
    place = b.text_input("Near a place", placeholder="Indore")
    chosen = [e for e in events if not kinds or e.kind in kinds]
    away: dict[feeds.Event, float] = {}
    if place.strip():
        try:
            found = find_place(place.strip())
        except requests.RequestException:
            found = None
            st.warning("The place search did not answer.")
        else:
            if found is None:
                st.warning("Place not found.")
        if found:
            name, lat, lng = found
            away = {e: km for km, e in feeds.near(chosen, lat, lng)}
            chosen = list(away)
            st.info(f"{len(chosen)} events within 500 km of {name}.")
    if chosen:
        st.map(pd.DataFrame({
            "lat": [e.lat for e in chosen], "lon": [e.lng for e in chosen], "colour": [COLOURS[e.level] for e in chosen],
            "size": [30_000 * feeds.LEVELS[e.level] for e in chosen],
        }), color="colour", size="size", zoom=4 if away else 1)
    for e in chosen[:50]:
        with st.expander(f"{BADGES[e.level]} {e.title} · {feeds.ago(e.time)}" + (f" · {away[e]:.0f} km away" if away else "")):
            st.markdown(f"**{e.level}.** {e.advice}")
            st.markdown(f"{e.time:%d %b %Y, %H:%M} UTC · {e.lat:.2f}, {e.lng:.2f} · [{e.source} report]({e.url})")

with steps_tab:
    left, right = st.columns(2)
    for i, name in enumerate(guidance.PROTOCOLS):
        with (left, right)[i % 2].container(border=True):
            st.markdown(guidance.steps(name, language))

st.caption("For information only. Always follow official instructions, and call your emergency number when lives are at risk.")
