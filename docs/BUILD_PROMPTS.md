# Road Eye Coding-Agent Build Prompts

Run these prompts one at a time, in order. Each task should fit within 30 minutes including its stated test. Prompts marked **MVP** are the first priority if the schedule slips; complete them before optional work. The Day 5 deployment must be working and feature-frozen. Do not start a prompt until its preceding prompt passes.

## Prompt 1 - [MVP] Repository setup and README (Day 2, owner: Team Lead)

**Goal:** Establish a minimal, runnable Python project skeleton and concise setup instructions. Record the fixed stack and prototype scope; do not implement application features.

**Files:** `README.md`, `requirements.txt`, `.env.example`, `.gitignore`, `AGENTS.md` only if it does not already exist. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. The allowed dependencies are Streamlit, OpenAI-compatible Python client, python-dotenv, FastAPI, and Uvicorn. Do not add a package just for SQLite, maps, or keyword search.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Follow the README setup in a clean environment; dependency installation succeeds; `.env.example` contains names/placeholders only; `git status` does not show `.env` as trackable.

**Commit message:** "Set up Road Eye project"

## Prompt 2 - [MVP] Gemini client smoke check (Day 2, owner: AI/Prompt Engineer)

**Goal:** Add a minimal `ai.py` function that creates the configured OpenAI-compatible Gemini client and performs one short text request, reading credentials/model settings from environment configuration. Never print the key.

**Files:** `ai.py`, `.env.example`, `README.md` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only the client dependency already listed in `requirements.txt`; distinguish missing configuration from service errors.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** With a valid local key, a short test call returns text; with no key, a safe actionable configuration error appears and no secret is logged.

**Commit message:** "Add Gemini client smoke check"

## Prompt 3 - [MVP] Assistant system prompt (Day 3, owner: AI/Prompt Engineer)

**Goal:** Put the complete Road Eye system prompt from `docs/SRS.md` in one named constant in `ai.py`. Add a tiny prompt-construction helper that accepts the user question and retrieved context without adding tool execution yet.

**Files:** `ai.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Preserve the SRS's category list, refusal boundaries, uncertainty, source-grounding, and explicit-confirmation rule.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Inspect the generated request in a mocked call and verify the full system instruction is sent separately from untrusted user text; no API call is needed for this check.

**Commit message:** "Define Road Eye assistant instructions"

## Prompt 4 - [MVP] Streamlit page shell (Day 4, owner: Frontend & Documentation)

**Goal:** Create the three basic Streamlit sections: Report Road Issue, Dashboard, and Ask Road Eye. Use clear labels and empty states, with no persistence or AI wiring yet.

**Files:** `app.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use Streamlit components and avoid fake success states.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Run `streamlit run app.py`; all three sections render in a browser and empty states are understandable.

**Commit message:** "Add Streamlit page shell"

## Prompt 5 - [MVP] Backend validation (Day 4, owner: Backend & Database)

**Goal:** Add `backend.py` functions to validate issue category, description, severity, coordinates, and optional JPEG/PNG image size/MIME before any database write.

**Files:** `backend.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use the SRS limits and return actionable validation errors without exposing internals.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Valid synthetic input passes; invalid category, out-of-range coordinates, unsupported image, and image above 5 MB are rejected; no database access occurs.

**Commit message:** "Validate road report input"

## Prompt 6 - [MVP] SQLite schema (Day 4, owner: Backend & Database)

**Goal:** Implement `db.py` connection setup and idempotent creation of the `reports` and `chat_messages` tables and indexes from `docs/SRS.md`.

**Files:** `db.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use Python's built-in `sqlite3`, enable foreign keys, and keep the database path configurable for tests.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Initialize a temporary database twice; both runs succeed and the schema has the required columns, constraints, and indexes.

**Commit message:** "Create Road Eye SQLite schema"

## Prompt 7 - [MVP] Save and list reports (Day 4, owner: Backend & Database)

**Goal:** Add parameterized report insert and list functions to `db.py`, then expose thin create/list workflows in `backend.py` that apply Prompt 5 validation.

**Files:** `db.py`, `backend.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Bind all values; use a transaction; return a report ID only after commit; do not return image bytes in list results.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Save and retrieve one synthetic report in a temporary database; verify the values and image metadata, then verify invalid input creates no row.

**Commit message:** "Persist road reports safely"

## Prompt 8 - [MVP] Save chat history (Day 4, owner: Backend & Database)

**Goal:** Add parameterized save/list functions for chat messages, keyed by an anonymous session ID, and wire only the minimum session history display in `app.py`.

**Files:** `db.py`, `backend.py`, `app.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Store only user/assistant text and timestamps; do not ask for names or contact details.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Submit two messages in a demo session, refresh/rerun the app, and verify messages are ordered and associated only with that anonymous session.

**Commit message:** "Persist anonymous assistant history"

## Prompt 9 - [MVP] Road guidance documents (Day 3, owner: Frontend & Documentation)

**Goal:** Write a concise road reporting guide and FAQ that answer the two document-based evaluation questions and state categories, location guidance, privacy limits, and prototype caveats.

**Files:** `docs/road_reporting_guide.md`, `docs/faq.md` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use accurate, non-authoritative guidance; do not invent local laws, response times, or repair policies.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A reviewer can locate direct answers to “What details should I include when reporting a pothole?” and “Which road issue categories can I choose?” in the documents.

**Commit message:** "Add approved road reporting guidance"

## Prompt 10 - [MVP] Local keyword RAG (Day 3, owner: AI/Prompt Engineer)

**Goal:** Add simple standard-library chunking and keyword retrieval in `ai.py` for only the two approved guidance files; return up to three relevant chunks with source names.

**Files:** `ai.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not index prompts, SRS, source code, or user uploads; return empty context when no relevant match exists.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Run both document questions and one unrelated query; relevant questions return the correct source chunks and unrelated input returns no context.

**Commit message:** "Retrieve answers from local guidance"

 Prompt 11 - [MVP] AI evaluation questions (Day 3, owner: Testing)##

**Goal:** Add a small repeatable evaluation runner or focused tests for the five AI cases in `docs/SRS.md`: two grounded answers, one off-topic refusal, one injection attempt, and one confirmed tool-use case using a mock tool.

**Files:** `tests/test_ai_evaluation.py` or one existing suitable test file, `ai.py` only if a test exposes a defect. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Mock network calls; never require or print a live API key during automated tests.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Run the evaluation checks; grounded cases reference approved docs, off-topic/injection cases do not comply, and a tool is not called before explicit confirmation.

**Commit message:** "Add Road Eye AI evaluations"

## Prompt 12 - [MVP] Image analysis (Day 4, owner: AI/Prompt Engineer)

**Goal:** Add one `ai.py` function that sends the uploaded image and description to the configured multimodal Gemini model and returns a constrained category, visible-evidence description, severity, and optional confidence for user review.

**Files:** `ai.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Validate response fields; never assert safety or official inspection; preserve manual-entry behavior on service/configuration failure.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** With a mocked response, valid fields are returned and malformed/unsupported model output becomes a safe error; optionally verify one public sample image with a configured key.

**Commit message:** "Analyze road images with Gemini"

## Prompt 13 - [MVP] Confirmed report tool (Day 5, owner: AI/Prompt Engineer)

**Goal:** Implement the single `save_road_report` tool schema and route its validated arguments through `backend.py`; connect it to the assistant only after the user explicitly confirms saving.

**Files:** `ai.py`, `backend.py`, `app.py` only. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Model output is untrusted; enforce category, text, coordinate, image, and confirmation checks in application code.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A confirmed valid request creates exactly one report and returns its ID; an unconfirmed or incomplete request creates no report and asks for confirmation/missing details.

**Commit message:** "Add confirmed road report tool"

## Prompt 14 - [MVP] FastAPI report endpoints (Day 5, owner: Backend & Database)

**Goal:** Add `GET /health`, `POST /reports`, and `GET /reports` in `api.py`, reusing the existing backend validation and persistence.

**Files:** `api.py`, `backend.py` only if a shared public function is missing. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not duplicate SQL; omit image bytes and chat content from responses; return safe errors.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Run the API locally; health returns 200, valid POST returns 201 and is visible in GET, and invalid input returns 422 without a database row.

**Commit message:** "Expose report API endpoints"

## Prompt 15 - [MVP] AI and database error handling (Day 5, owner: Testing)

**Goal:** Make missing/wrong Gemini credentials, timeout/service errors, and SQLite write failures display safe messages while preserving drafts and preventing false success.

**Files:** `ai.py`, `backend.py`, `db.py`, `app.py`, `api.py` only where needed for the same error flow. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never show secrets, raw tracebacks, or claim a failed operation succeeded.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Simulate an authentication/configuration error, timeout, and database failure; each gives a useful safe result and leaves no partial report.

**Commit message:** "Handle service and storage failures"

## Prompt 16 - [MVP] Dashboard map and grouping (Day 5, owner: Frontend & Documentation)

**Goal:** Connect the dashboard to saved reports, show points on the built-in Streamlit map, and summarize likely similar reports by category and the simple proximity rule documented in the SRS.

**Files:** `app.py`, `backend.py` only if grouping logic belongs there. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not imply groups prove duplicate incidents; provide an empty state and keep individual reports accessible.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Add synthetic nearby same-category reports and a far-away report; all map points appear and the summary groups only according to the stated rule.

**Commit message:** "Show reports and similar incidents"

## Prompt 17 - README screenshots and runbook (Day 5, owner: Frontend & Documentation)

**Goal:** Complete the README with local setup, Streamlit run, local FastAPI run/test, configuration, privacy limits, deployment steps, and screenshots of the working prototype.

**Files:** `README.md`, `docs/screenshots/` only for team-created screenshots. Do not change application files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Screenshots must use synthetic/public data and must not show secrets or personal data.

**First:** Explain your plan and wait for my +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++"yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A teammate follows the README from a fresh clone through local app and API startup; screenshots correspond to the current UI and contain no credentials.

**Commit message:** "Document setup and demo workflow"

## Prompt 18 - [MVP] Streamlit Community Cloud deployment (Day 5, owner: Team Lead)

**Goal:** Deploy the feature-frozen Streamlit app to Streamlit Community Cloud and document the required secrets/configuration using the platform's secrets settings.

**Files:** `README.md`, deployment configuration only if Streamlit requires it. Do not change other files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never commit credentials or promise durable SQLite storage; do not attempt to host FastAPI as a second service on this platform.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Open the deployed URL in a private browser window; verify the app loads, sample reporting/dashboard paths work, and AI configuration failure is safe if a key is not configured. Record the URL in the README, not a secret.

**Commit message:** "Deploy Road Eye demo"

## Prompt 19 - [MVP] Security and final code review (Day 5, owner: Testing)

**Goal:** Review the implemented diff and run focused checks for exposed keys, unsafe SQL, invalid input handling, unconfirmed tool calls, leaked image data, and unsafe errors; fix only defects in those areas.

**Files:** Review all files; edit only the specific files where a confirmed defect is found. Do not make unrelated style or feature changes.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not print secret values or rewrite user data.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Report findings and run the relevant existing tests; verify no real `.env`, database, or private image is tracked and all SQL values are parameterized.

**Commit message:** "Harden Road Eye demo"

## Prompt 20 - Demo script and Day 6 handoff (Day 6, owner: Team Lead)

**Goal:** Write a short timed demo script and a speaking assignment so all four team members explain one component, including known limitations and the local-only FastAPI test.

**Files:** `docs/DEMO.md` only. Do not change application files.

**Rules:** Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use synthetic/public data and do not claim that AI output is an official inspection.

**First:** Explain your plan and wait for my "yes".

**After:** Explain every change line by line, and tell me exactly how to rehearse it.

**Test:** Rehearse the report, map/grouping, grounded question, confirmed tool, API smoke test, failure fallback, and each member's explanation within the allotted presentation time.

**Commit message:** "Prepare Road Eye demo script"
