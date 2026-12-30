import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import anthropic
import pytest
import requests
from streamlit.testing.v1 import AppTest

import assistant
import feeds
import guidance

ROOT = Path(__file__).parents[1]
SAMPLES = {feeds.GDACS: "gdacs.json", feeds.USGS: "usgs.json"}  # real answers, saved on 30 Dec 2026
NOW = datetime(2026, 12, 30, 12, tzinfo=UTC)


def saved(url, **_):
    data = json.loads((ROOT / "tests" / "data" / SAMPLES[url]).read_text(encoding="utf-8"))
    return SimpleNamespace(raise_for_status=lambda: None, json=lambda: data)


def event(level="Low", kind="Earthquake", lat=0.0, lng=0.0, source="USGS", time=NOW):
    return feeds.Event(kind, f"{kind} {level}", level, lat, lng, time, source, "https://x.test")


def test_both_feeds_are_read_and_sorted_by_severity():
    events, failed = feeds.current_events(saved)
    assert not failed
    assert {e.source for e in events} == {"GDACS", "USGS"}
    assert events[0].level == "Critical" and events[0].kind == "Cyclone"
    order = [feeds.LEVELS[e.level] for e in events]
    assert order == sorted(order, reverse=True)
    assert all(-90 <= e.lat <= 90 and -180 <= e.lng <= 180 for e in events)


def test_the_same_quake_from_two_sources_is_shown_once():
    both = [event("Low"), event("High", source="GDACS", lat=0.3, time=NOW + timedelta(seconds=20))]
    assert [e.level for e in feeds.remove_duplicates(both)] == ["High"]
    apart = [event(), event(source="GDACS", time=NOW + timedelta(hours=1)), event(source="GDACS", lat=20)]
    assert len(feeds.remove_duplicates(apart)) == 3
    real, _ = feeds.current_events(saved)
    quakes = [e for e in real if e.title.startswith("M 6.0") and "Argentina" in e.title]
    assert len(quakes) == 1


def test_one_dead_feed_does_not_hide_the_other():
    def half(url, **_):
        if url == feeds.GDACS:
            raise requests.ConnectionError
        return saved(url)

    events, failed = feeds.current_events(half)
    assert failed == ["GDACS"] and events


@pytest.mark.parametrize("alert, magnitude, level", [("red", 5, "Critical"), ("green", 6.5, "Medium"), (None, 7.4, "High"), (None, 5, "Low")])
def test_quake_severity(alert, magnitude, level):
    assert feeds._quake_level(alert, magnitude) == level


def test_distance_near_and_ago():
    assert feeds.distance_km(22.72, 75.86, 28.61, 77.21) == pytest.approx(669, abs=8)  # Indore to Delhi
    found = feeds.near([event(lat=1), event(lat=3), event(lat=40)], 0, 0)
    assert [round(km) for km, _ in found] == [111, 334]
    assert feeds.ago(NOW - timedelta(minutes=5), NOW) == "less than an hour ago"
    assert feeds.ago(NOW - timedelta(hours=3), NOW) == "3 hours ago"
    assert feeds.ago(NOW - timedelta(days=5), NOW) == "5 days ago"


@pytest.mark.parametrize("question, names", [
    ("What should I do during an earthquake?", ["earthquake"]), ("How much water goes in my kit?", ["kit"]), ("There is smoke in the hall", ["wildfire"]),
    ("बाढ़ में क्या करें?", ["flood"]), ("भूकंप आ रहा है", ["earthquake"]), ("is it safe to drink", [])])
def test_questions_find_the_right_steps(question, names):
    assert guidance.find(question) == names


def test_every_protocol_is_complete_in_both_languages():
    for name, (_, english, hindi) in guidance.PROTOCOLS.items():
        assert len(english) == len(hindi) >= 5, name
        assert "112" in guidance.steps(name, "hi")


def test_offline_answers_use_only_real_events():
    events, _ = feeds.current_events(saved)
    text = assistant.offline_answer("What disasters are active right now?", events)
    assert events[0].title in text
    assert "did not answer" in assistant.offline_answer("What is happening now?", [])
    assert "Drop to your hands" in assistant.offline_answer("What should I do now in an earthquake?", events)


class FakeClaude:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self.create))

    def create(self, **request):
        self.calls.append({**request, "messages": list(request["messages"])})
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        text, reason = reply
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)], stop_reason=reason)


QUESTION = [{"role": "user", "content": "earthquake?"}]


def test_claude_gets_the_live_events_and_a_paused_turn_continues():
    claude = FakeClaude(("Part one. ", "pause_turn"), ("Part two.", "end_turn"))
    assert assistant.answer(QUESTION, [event("High", "Flood")], client=claude) == "Part one. Part two."
    assert "Flood High" in claude.calls[0]["system"]
    assert len(claude.calls[1]["messages"]) == 2


def test_the_built_in_steps_replace_a_failed_or_refused_answer():
    for reply in (anthropic.APIConnectionError(request=SimpleNamespace()), ("", "refusal"), ("", "end_turn")):
        assert "Drop to your hands" in assistant.answer(QUESTION, [], client=FakeClaude(reply))


def test_app(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    monkeypatch.setattr(requests, "get", saved)
    monkeypatch.setattr(feeds.current_events, "__defaults__", (saved,))
    app = AppTest.from_file(str(ROOT / "main.py"), default_timeout=40).run()
    assert not app.exception
    next(b for b in app.button if b.label == "Earthquake").click().run()
    assert [m.name for m in app.chat_message] == ["user", "assistant"]
    assert "Drop to your hands" in app.chat_message[1].markdown[0].value
    app.chat_input[0].set_value("<img src=x onerror=alert(1)> flood").run()
    assert len(app.chat_message) == 4 and not app.exception
