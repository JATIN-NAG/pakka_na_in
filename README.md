# Pakka Na?

**Say it. Count on it.**

Live website: [**https://pakka-na.onrender.com**](https://pakka-na.onrender.com)

Pakka Na? is a mobile-first, voice-first work-record tool for Indian small businesses that agree custom work through conversation. It works for tailoring, jewellery repair, appliance repair, fabrication, printing, vehicle service and other informal or semi-formal businesses.

The owner teaches the app which details matter once. During each customer conversation, the phone captures a transcript. Review turns that conversation into a structured Pakka, flags missing required details and reads the summary aloud. A closing “Pakka na?” / “Pakka” exchange adds an **Agreed while talking** tag. It does not claim to be a signature or final customer confirmation.

## Working prototype

- One-time business setup with voice or text description
- Demo name gate with session-scoped business profiles
- Suggested Pakka Points, optional by default
- Owner-controlled required fields and custom fields
- Mobile voice capture through browser speech recognition
- Editable typed fallback when microphone recognition is unavailable
- Exactly three controls during a conversation: **New**, **Talk/Pause/Resume**, **Review**
- Automatic transcript saving
- Structured Review summary with missing-required-field warnings
- Double-Pakka detection near the end of the conversation
- Phone read-aloud of the summary
- Saved records with versioned later edits
- Circular profile menu with **Home**, **All Pakkas**, **Edit business profile**, and **Edit Pakka Points**
- Persistent light/dark appearance switch in the profile menu
- Searchable Pakka history
- Rules mode that works without any API key
- Optional Gemini extraction with deterministic fallback

## Demo flow

1. Open Pakka Na? on a phone-sized Chrome window and enter the exact owner name.
2. A returning demo owner reopens only that profile; a new name starts business setup and Pakka Points.
3. Tap **Start a Pakka**, then **Talk**.
4. Speak naturally with the customer. Pause whenever needed.
5. Tap **Review**. Pakka Na? structures what it heard and lists required details that are still missing.
6. Tap **Resume**, say the missing details, and return to Review.
7. Starting **New** saves the current Pakka automatically.
8. Use the profile circle to see all records or update the reusable business setup.

### Jewellery repair example

Configure Pakka Points such as Customer, Item, Repair requested, Price, Advance and Delivery. Then say:

> Customer name is Asha. Repair the broken clasp on her gold chain and polish it. Total is 1,200 rupees. Advance is 500 rupees. Collection is Saturday evening. Pakka na? Pakka.

Review extracts the customer, chain, requested repair, price, advance and collection time. The final two Pakkas add the **Agreed while talking** tag.

## Run locally with Docker Compose

Docker Desktop is the only prerequisite. No API key or `.env` file is required.

```bash
docker compose up --build
```

Open [http://localhost:8080](http://localhost:8080).

Docker Compose starts:

- Django and Gunicorn on host port `8080`
- PostgreSQL 16 with a persistent named volume

Stop the app with:

```bash
docker compose down
```

The database remains available for the next start. Add `-v` only when you intentionally want to delete all local Pakka data.

A newly created PostgreSQL database starts empty. Existing sample profiles appear only when you reuse a database volume that already contains them. The name gate is intentionally demo-only and is not production authentication; use phone OTP or another verified identity method before a real rollout.

## Run tests

```bash
docker compose build web
docker compose run --rm web python manage.py test
```

The suite covers the core voice-first flow, double-Pakka behavior, missing required details, settings screens, searchable history and the jewellery-repair example.

## Optional direct Python run

When `DATABASE_URL` is absent, Django uses local SQLite for convenience.

```bash
cd pakka_na
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py test
python manage.py runserver
```

The direct server uses [http://localhost:8000](http://localhost:8000).

## Architecture

```text
Phone browser
  Browser speech recognition and speech synthesis
        |
        v
Django views and JSON transcript endpoint
        |
        +-- deterministic extraction and double-Pakka rules
        +-- optional Gemini extraction with evidence
        |
        v
PostgreSQL
  business profile, Pakka Points, transcripts, summaries and revisions
```

### AI boundary

Gemini is optional. When configured, it can:

- suggest business-specific Pakka Points
- extract candidate values from the transcript
- attach a short evidence excerpt to each extracted value

Application code always controls required-field checks, status, revisions and the double-Pakka tag. If Gemini is unavailable, the working rules engine takes over. The AI never invents a missing value.

## Privacy and product boundaries

Pakka Na? stores transcript text, structured values, timestamps, status and revisions. The prototype does not store raw conversation audio and does not perform speaker recognition or voice biometrics.

The prototype deliberately does not implement WhatsApp APIs, customer webhooks or legal-signature claims. The roadmap proposes exactly two customer messages after owner review:

1. A generated voice note reading the summary
2. The same written summary with **Pakka** and **Request change** actions

That roadmap should be presented as future work, not as a feature in the current build.

## Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | Docker supplies it | PostgreSQL connection string |
| `DJANGO_SECRET_KEY` | Production only | Django signing key |
| `DJANGO_DEBUG` | No | Set to `0` in production |
| `ALLOWED_HOSTS` | Production only | Comma-separated hosts |
| `CSRF_TRUSTED_ORIGINS` | Hosted HTTPS only | Comma-separated full origins |
| `AI_MODE` | No | `rules`, `auto`, or `gemini` |
| `GEMINI_API_KEY` | No | Optional Gemini Developer API key |
| `GEMINI_MODEL` | No | Gemini model name |

The example file is at `pakka_na/.env.example`. Copy it to `pakka_na/.env` only when you want to change defaults.

## Project structure

```text
README.md                  Project documentation and run instructions
docker-compose.yml         Root-level Django and PostgreSQL local stack
pakka_na/
  Dockerfile               Application container definition
  core/                    Models, views, extraction rules and tests
  pakka_site/              Django settings and URL configuration
  templates/core/          Mobile-first application screens
  static/css/app.css       Purple/orange responsive design
  static/js/               Voice capture, autosave, setup and read-aloud
  render.yaml              Optional Render deployment blueprint
```

## Optional Render deployment

The existing `pakka-na-db` database should be reused. The repository's `pakka_na/render.yaml` defines only the web service, so it cannot accidentally create a second database.

For a private GitHub repository, connect Render's GitHub provider and grant it access to only that repository. A pasted repository URL works only when the repository is public.

Create a Docker web service in Singapore and set:

- `DATABASE_URL` to the existing database's **Internal Database URL**
- `DJANGO_DEBUG=0`
- `AI_MODE=rules`
- `DJANGO_SECRET_KEY` to a generated secret
- `ALLOWED_HOSTS` to the assigned `onrender.com` hostname
- `CSRF_TRUSTED_ORIGINS` to the full `https://...onrender.com` origin
- Health check path to `/healthz/`

The database and web service must use the same Render region. The app binds to Render's `PORT`, runs migrations, collects static files and starts Gunicorn automatically. Free hosting limitations can change, so confirm Render's current terms before relying on it for evaluation.
