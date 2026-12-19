# 🌌 AtlasMind

### Explore smarter. Travel further.

AtlasMind is an AI-powered travel planning platform that combines personalized itinerary generation, destination discovery, budget intelligence, interactive maps, weather forecasts and a context-aware AI travel assistant.

## Features

- 🧭 AI-powered personalized travel itineraries
- 🌍 Intelligent destination recommendations
- 🖼️ Dynamic destination photography
- 💰 Budget analytics and expense simulations
- 🗺️ Interactive destination maps
- 🌤️ Weather intelligence
- 🤖 Context-aware AI travel Copilot
- ✨ Natural-language itinerary modification
- 🗂️ Journey management and version history
- 📄 PDF travel guide export
- 🌌 Obsidian Luxe interface with an editorial travel dashboard and date-aware itinerary calendar

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit, HTML, CSS |
| AI | Groq API |
| Backend | Python |
| Validation | Pydantic |
| Database | SQLite |
| Analytics | Pandas, Plotly |
| Maps | Leaflet, OpenStreetMap, Open-Meteo/GeoNames, Nominatim |
| Weather | Open-Meteo |
| Photography | Unsplash API |
| PDF Export | ReportLab |
| Testing | Pytest |

## Architecture

AtlasMind uses a modular architecture separating presentation components, AI services, prompt engineering, validation, persistence and utility functions.

## Local Installation

Clone the repository and navigate to the project directory.

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example`:

```dotenv
GROQ_API_KEY=your_groq_api_key
UNSPLASH_ACCESS_KEY=your_unsplash_access_key
PUBLIC_DEMO=false
```

Launch the application:

```bash
streamlit run app.py
```

## Testing

```bash
pip install -r requirements-dev.txt
python -m pytest tests -v
```

## Limitations

AI-generated travel recommendations and budget estimates may be inaccurate. Users should independently verify prices, opening hours, entry requirements and travel conditions.

Destination photographs are illustrative and may not depict the exact recommended location.

The current SQLite journey storage is intended for a local, single-user prototype. Production multi-user deployment requires authentication and isolated persistent storage.

## Acknowledgments

Groq, Streamlit, Unsplash, OpenStreetMap contributors, Open-Meteo and the open-source Python ecosystem.

## Author

Ritaja

Built as an AI-powered travel technology portfolio project.

## Obsidian Luxe redesign

The interface combines obsidian, champagne gold, emerald and warm ivory. It uses dynamic Unsplash imagery, shared visual components, responsive layout, and optional trip dates in a session-only dashboard calendar. The existing backend and public demonstration storage safeguards are retained.

## Journey Upgrade
See [JOURNEY_UPGRADE.md](JOURNEY_UPGRADE.md) for the dated trip workflow, departure and round-trip fare estimates, direct Leaflet map, and deployment instructions.
