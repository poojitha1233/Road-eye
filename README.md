# Road Eye

Road Eye is a student workshop prototype for reporting visible road conditions. It provides a Streamlit report/dashboard/assistant shell, a local FastAPI service, SQLite persistence, Gemini image analysis, and local document-grounded answers.

AI suggestions are not official road inspections. Similar-report groups are approximate convenience summaries, not proof that two reports describe the same incident.

## Fixed stack

- Python 3.11 or newer
- Streamlit
- OpenAI-compatible Python client for Gemini
- FastAPI and Uvicorn
- `python-dotenv`
- Python's built-in `sqlite3`
- Standard-library keyword retrieval
- Streamlit Community Cloud for the hosted UI

The approved Python dependencies are listed in `requirements.txt`. SQLite and keyword retrieval do not require extra packages.

## Fresh-clone setup

Run all commands from the project root.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### macOS/Linux

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify the environment:

```sh
python --version
python -c "import streamlit, openai, dotenv, fastapi, uvicorn; print('Road Eye dependencies are ready')"
```

The Python version must be 3.11 or newer.

## Configuration

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

On macOS/Linux:

```sh
cp .env.example .env
```

Set these values in `.env` only when Gemini requests are needed:

```env
GEMINI_API_KEY=replace_with_your_gemini_api_key
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
GEMINI_MODEL=replace_with_a_supported_gemini_model
```

Never commit `.env` or put real credentials in source files. `.env` is ignored by Git. Streamlit Community Cloud should use app secrets with the same names.

For local API tests, a different SQLite path can be selected:

```powershell
$env:ROAD_EYE_DATABASE_PATH="C:\path\to\road_eye_test.db"
```

## Run the Streamlit app

```sh
python -m streamlit run app.py
```

Open `http://localhost:8501`.

The app contains:

- **Report Road Issue:** report fields and a clear not-connected placeholder at the page shell stage.
- **Dashboard:** saved reports, a built-in map, likely-similar summaries, and individual report details.
- **Ask Road Eye:** anonymous session history and a confirmation-gated report save form.

The dashboard uses the local `road_eye.db` SQLite file by default. Streamlit Community Cloud storage is ephemeral and is not a durable shared database.

## Run the local FastAPI service

Start the API in a separate terminal:

```sh
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open the local API documentation at `http://127.0.0.1:8000/docs`.

The API is local/test-only. It is not hosted as a separate service by Streamlit Community Cloud.

### API smoke test

Health:

```sh
curl http://127.0.0.1:8000/health
```

Create a synthetic report:

```sh
curl -X POST http://127.0.0.1:8000/reports -H "Content-Type: application/json" -d "{\"issue_type\":\"pothole\",\"description\":\"Synthetic pothole near the road edge\",\"severity\":\"medium\",\"confidence\":0.82,\"latitude\":12.9716,\"longitude\":77.5946}"
```

List reports:

```sh
curl http://127.0.0.1:8000/reports
```

Invalid input should return `422` and create no row.

## Gemini smoke check

With valid Gemini configuration:

```sh
python ai.py
```

The command makes one short text request and prints the response. Missing or placeholder configuration produces a safe configuration error and does not make a request. The API key is never printed.

## Automated checks

Run the offline AI evaluation checks:

```sh
python -m unittest discover -s tests -p test_ai_evaluation.py -v
```

Compile the Python modules:

```sh
python -m py_compile ai.py app.py api.py backend.py db.py tests/test_ai_evaluation.py
```

## Screenshots

Team-created screenshots show the current Streamlit shell and local FastAPI documentation. They contain only synthetic UI text and no credentials.

- [Streamlit UI](docs/screenshots/streamlit-ui.png)
- [FastAPI documentation](docs/screenshots/api-docs.png)

## Streamlit Community Cloud deployment

The deployed app is the Streamlit UI only. FastAPI remains a local/test service and is not hosted as a second Community Cloud app.

1. Create a GitHub repository containing this project and push the feature-frozen code.
2. Open Streamlit Community Cloud and create a new app from that repository.
3. Set the main file to `app.py`.
4. In the app's **Advanced settings > Secrets**, add the Gemini configuration using TOML syntax:

   ```toml
   GEMINI_API_KEY = "replace_with_your_gemini_api_key"
   GEMINI_MODEL = "replace_with_a_supported_gemini_model"
   GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
   ```

5. Deploy the app. If Gemini is not configured, the app should still load and report a safe configuration error when AI analysis is requested.
6. Open the deployed URL in a private browser window and verify:
   - The Streamlit app loads.
   - The Report Road Issue, Dashboard, and Ask Road Eye tabs render.
   - Synthetic report/dashboard paths work.
   - Missing or wrong Gemini configuration produces a safe message without showing a key or traceback.
7. Record the deployed URL below after the deployment is verified.

**Deployment URL:** Not recorded yet. This workspace is not a Git repository and has no GitHub remote, so a Community Cloud deployment could not be created or verified from this environment.

Do not commit `.env`, `.streamlit/secrets.toml`, SQLite databases containing real submissions, private uploads, or secret-bearing screenshots. The deployed SQLite file is ephemeral and may be reset; do not promise durable shared storage.

## Privacy and prototype limits

- Use only public, synthetic, or team-created images and locations.
- Do not upload identifiable people, vehicle plates, personal contact details, or private images.
- Road Eye does not collect names, phone numbers, email addresses, or account credentials.
- AI output is reviewable suggestion text, not an official inspection.
- The local SQLite file may be reset and is not durable production storage.
- FastAPI is started and tested locally only.

## Project documents

- [`docs/SRS.md`](docs/SRS.md): requirements, schema, API, and test plan.
- [`docs/BUILD_PROMPTS.md`](docs/BUILD_PROMPTS.md): ordered implementation prompts.
- [`docs/road_reporting_guide.md`](docs/road_reporting_guide.md): approved road-reporting guidance.
- [`docs/faq.md`](docs/faq.md): approved category and prototype FAQ.
- [`AGENTS.md`](AGENTS.md): repository rules.
