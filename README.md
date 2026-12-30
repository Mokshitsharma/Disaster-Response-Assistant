<!-- readme-refresh 2026-11 -->
<div align="center">

# 🚨 Disaster Response Assistant

**An emergency-guidance chat assistant**

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" /> <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" /> <img src="https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=anthropic&logoColor=white" alt="Claude" />

</div>

<!-- headline -->
- Real events from **GDACS** (United Nations and European Commission) and **USGS** on one map, scored by severity, with no key
- **9** built-in safety guides in English and Hindi that work offline, and Claude with web search for everything else
- Emergency contacts for **6** countries and regions

[**Live demo**](https://disaster-management-ms.streamlit.app/) · [**Research notes**](docs/RESEARCH_NOTES.md)
<!-- /headline -->

## ✨ Highlights

- Live world map of earthquakes, cyclones, floods, wildfires, volcanoes and droughts, refreshed every 10 minutes
- "Near a place": type a city and see what is happening within 500 km
- Ask in English or Hindi; without an API key the answers come from the live feeds and the built-in guides
- The same earthquake from two agencies is shown once, at the more serious level

<!-- body -->
---

## 📌 Problem Statement

During natural disasters — earthquakes, wildfires, floods, hurricanes — people need fast, reliable, actionable information. But in a crisis:

- Emergency hotlines are overwhelmed and unavailable
- Information is scattered across news sites, government portals, and social media
- People don't know the correct step-by-step safety protocol for their specific situation
- Responders have no unified system to track multiple simultaneous disasters with severity prioritization
- There is no intelligent system that combines real-time information search with personalized emergency guidance in one place

The result: delayed decisions, panic, and preventable harm.

---

## 💡 My Solution

One screen that joins three things people need in a crisis:

1. **What is happening**: official alerts from GDACS and USGS, with severity, advice, time and a link to the report
2. **What to do**: short, numbered safety steps for earthquake, tsunami, cyclone, tornado, flood, fire, heatwave,
   emergency kit and evacuation
3. **Answers**: Claude gets the live event list with every question, can search the web, and is told never to invent an
   event, a number or a shelter

Every step has a fallback. If one feed fails, the other still shows and the app says so. If Claude is not available, the
built-in guides answer.

---

## 📊 Severity

| Level | When | Advice |
|---|---|---|
| **Critical** | Red alert from GDACS or USGS | Follow official orders now. Be ready to leave at once. |
| **High** | Orange alert, or magnitude 7+ before an alert is out | Prepare to leave and watch official alerts closely. |
| **Medium** | Yellow USGS alert, or magnitude 6+ | Stay informed and check your emergency plan. |
| **Low** | Everything else | No special action. Watch for updates. |

---

## ⚙️ Architecture

```
feeds.py      GDACS + USGS -> one event format -> remove duplicates -> sort by severity and time
guidance.py   safety steps in English and Hindi, emergency numbers
assistant.py  question + live events -> Claude with web search -> or guides and feeds when it is not available
main.py       Streamlit: Ask, Live events, Safety steps
```

**Tech stack:** Python, Streamlit, Claude (Anthropic SDK, server-side web search), GDACS API, USGS feeds, Open-Meteo
geocoding, pytest.

---

## 🚀 Getting Started

```bash
git clone https://github.com/Mokshitsharma/Disaster-Response-Assistant.git
cd Disaster-Response-Assistant
pip install -r requirements.txt
streamlit run main.py
```

It works at once, without a key. For AI answers, copy `.env.example` to `.env` and add your `ANTHROPIC_API_KEY`.

Tests: `pip install -r requirements-dev.txt && pytest`. They run offline on saved answers from both feeds.

### Example questions

```
What disasters are active right now?
What should I do during an earthquake?
बाढ़ में क्या करें?
```

---

## ⚠️ Disclaimer

This tool is for **information and coordination purposes only**. Always follow official emergency guidance and call emergency services when lives are at risk.

| Country | Emergency Number |
|---|---|
| 🇮🇳 India | 112 |
| 🇺🇸 USA | 911 |
| 🇪🇺 Europe | 112 |
| 🇬🇧 UK | 999 |
| 🇦🇺 Australia | 000 |
| 🇨🇦 Canada | 911 |

---

## 👤 Author

**Mokshit Sharma**
B.Tech + M.Tech (Dual Degree) — AI & Data Science | DAVV, Indore
📧 sharman48520@gmail.com | 🌐 [mokshitsharma27.vercel.app](https://mokshitsharma27.vercel.app)
🔗 [LinkedIn](https://linkedin.com/in/mokshit-sharma-75b5ab305) | 💻 [GitHub](https://github.com/Mokshitsharma)

---

⭐ Star this repo if you found it useful!

---

<div align="center"><sub>Built by <a href="https://github.com/Mokshitsharma">Mokshit Sharma</a> · <a href="https://mokshitsharma27.vercel.app/">Portfolio</a> · <a href="https://www.linkedin.com/in/mokshit-sharma-75b5ab305">LinkedIn</a></sub></div>
