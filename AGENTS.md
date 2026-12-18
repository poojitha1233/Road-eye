# Road Eye Agent Rules

These rules apply to coding agents working in this repository.

1. Keep code simple, readable, and small enough for a III-year CSE student to explain line by line.
2. Use clear names and plain-English comments only where they clarify non-obvious behavior. Do not add comments that merely repeat the code.
3. Never put API keys, passwords, tokens, or other secrets in source code, documentation examples, screenshots, logs, or commits. Read local secrets from `.env` and deployment secrets from the platform's secret configuration. Keep `.env` ignored by Git.
4. Do not add, remove, or upgrade packages without asking the team first. The fixed stack is Python 3.11+, Streamlit, an OpenAI-compatible client for Gemini, FastAPI, Uvicorn, python-dotenv, and Python's built-in SQLite. Prefer the standard library for other needs.
5. Change only the files named in the current task. If another file must change, stop and explain why before editing it.
6. Before editing, explain the plan and wait for the user's explicit "yes". Do not begin the task until approval is given.
7. After editing, explain each change line by line and give exact commands/actions to test it. Report tests that were not run.
8. Reuse shared validation and persistence in `backend.py`; do not duplicate report rules in Streamlit or FastAPI routes.
9. Use parameterized SQL for every value. Never concatenate user or model input into SQL. Validate model output as untrusted input.
10. Require explicit user confirmation before the AI tool saves a report. Validate tool arguments again in backend code; never let the model bypass application checks.
11. Use only public, synthetic, or team-created demo data. Do not add real personal data, identifiable people, vehicle plates, or private images.
12. Keep the approved technology and deployment target fixed. Streamlit Community Cloud hosts the UI; document FastAPI as locally runnable/testable rather than implying it is separately hosted there.
13. Do not make claims that AI output is an official inspection or that similar-report grouping proves duplicate incidents. Show uncertainty and preserve manual review.
14. Do not commit generated SQLite databases, private uploads, caches, `.env`, or secret-bearing screenshots.
