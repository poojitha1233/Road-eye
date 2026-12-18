# Road Eye Day 6 Demo

Use public or synthetic data only. Do not show real credentials, personal information, vehicle plates, private images, or a real database.

## Presentation plan

Target duration: 10 minutes.

| Time | Speaker | Demo or explanation |
|---|---|---|
| 0:00-0:45 | C.V. Rohini | Introduce Road Eye, its prototype scope, and the non-authoritative AI caveat. |
| 0:45-2:15 | C. Barghavi | Show the report form, enter synthetic details, and explain manual-entry fallback. |
| 2:15-3:30 | B. Poojitha Chowdhary | Show the dashboard map, nearby same-category summary, far-away report, and individual records. |
| 3:30-4:45 | C.V. Rohini | Ask the two grounded questions and explain source labels and no-context fallback. |
| 4:45-6:00 | B. Poojitha Chowdhary | Demonstrate the confirmed report tool; show that no row is created before confirmation. |
| 6:00-7:15 | B. Keerthi | Run the local FastAPI health, valid POST, GET, and invalid POST checks. |
| 7:15-8:15 | B. Keerthi | Show the wrong-key or mocked timeout fallback and explain that no partial report is created. |
| 8:15-9:15 | C. Barghavi | Explain the Streamlit UI, session history, and deployment/privacy limits. |
| 9:15-10:00 | C.V. Rohini | Close with known limitations and invite questions. |

## Speaking assignments

### C.V. Rohini — Team Lead and AI/Prompt Engineer

Explain:

- Road Eye is a workshop prototype, not an official inspection or authority service.
- The system prompt and approved local guidance constrain AI answers.
- The model output is untrusted and is validated before use.
- AI service/configuration errors preserve manual entry.

### B. Poojitha Chowdhary — Backend & Database

Explain:

- `backend.py` owns validation and report workflows.
- `db.py` uses parameterized SQL and transactions.
- The confirmed tool routes through the same backend function.
- SQLite storage is local/ephemeral and FastAPI is tested locally only.

### C. Barghavi — Frontend & Documentation

Explain:

- Streamlit separates report, dashboard, and assistant sections.
- The dashboard map and individual report details remain accessible.
- Grouping is approximate and does not prove duplicate incidents.
- The README documents setup, secrets, deployment, privacy, and limitations.

### B. Keerthi — Testing

Explain:

- Offline AI evaluation checks cover grounded, off-topic, injection, and confirmation cases.
- Invalid input and database failures must create no partial report.
- The local API smoke test verifies health, valid POST/GET, and invalid input.
- The team uses synthetic/public data and never prints secrets.

## Demo setup

Before the presentation:

1. Start Streamlit with `python -m streamlit run app.py`.
2. Start FastAPI in a separate terminal with `python -m uvicorn api:app --host 127.0.0.1 --port 8000`.
3. Use a temporary database with `ROAD_EYE_DATABASE_PATH` if the demo must start empty.
4. Prepare three synthetic reports:
   - Two same-category reports at nearby coordinates.
   - One far-away report.
   - No identifiable people, vehicle plates, private images, or real locations.
5. Keep a wrong-key or mocked timeout example ready so the demo does not depend on live Gemini availability.

## Timed rehearsal script

### 1. Opening — C.V. Rohini

Say:

> Road Eye is a student workshop prototype for reporting visible road conditions. It helps users review a suggested category and description, choose a location, and save a report. AI suggestions are reviewable estimates, not official road inspections.

### 2. Report workflow — C. Barghavi

Use synthetic data:

- Category: `pothole`
- Description: `Synthetic pothole near the road edge`
- Latitude: `12.9716`
- Longitude: `77.5946`
- Severity: `medium`

Show the report form and explain that a real image-analysis failure leaves manual entry available. Do not claim a live AI result unless Gemini is configured and tested.

### 3. Dashboard and grouping — B. Poojitha Chowdhary

Show:

- All three synthetic map points.
- The nearby same-category reports grouped by the two-decimal coordinate bucket rule.
- The far-away report in a separate group.
- Individual report expanders.

Say:

> This summary is approximate. It does not prove that two reports describe the same physical incident.

### 4. Grounded questions — C.V. Rohini

Ask:

1. “What details should I include when reporting a pothole?”
2. “Which road issue categories can I choose?”

Point out the source filename and that unsupported questions produce a no-context fallback.

### 5. Confirmed tool — B. Poojitha Chowdhary

Show a valid proposed report and first submit without the confirmation checkbox. Explain that no row is created. Then select the confirmation checkbox and submit. State the returned report ID only after the tool returns success.

### 6. Local API smoke test — B. Keerthi

Run:

```sh
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/reports -H "Content-Type: application/json" -d "{\"issue_type\":\"pothole\",\"description\":\"Synthetic API pothole\",\"severity\":\"medium\",\"latitude\":12.9716,\"longitude\":77.5946}"
curl http://127.0.0.1:8000/reports
curl -X POST http://127.0.0.1:8000/reports -H "Content-Type: application/json" -d "{\"issue_type\":\"pothole\",\"description\":\"Invalid coordinate\",\"severity\":\"low\",\"latitude\":91,\"longitude\":77.5946}"
```

Explain that the API is local/test-only and not hosted as a second Streamlit Community Cloud service.

### 7. Failure fallback — B. Keerthi

Use a wrong key, missing key, or mocked timeout. Show:

- A safe actionable message.
- No key or traceback.
- Manual entry remains available.
- A failed database operation creates no partial report.

### 8. Known limitations — C. Barghavi

State:

- SQLite storage is local and ephemeral.
- The app is a controlled workshop demo, not a production service.
- AI output can be wrong and must be reviewed.
- Similar-report grouping is approximate.
- FastAPI is tested locally only.
- No official inspection, repair, response, or enforcement action is promised.

### 9. Close — C.V. Rohini

End with:

> The demo shows a reviewable, validated workflow with safe fallbacks. It does not establish official facts or duplicate incidents.

## Rehearsal checklist

Rehearse in this order:

- [ ] Report form and synthetic details.
- [ ] Map points and grouping rule.
- [ ] Both grounded questions.
- [ ] Off-topic or injection refusal.
- [ ] Confirmed tool creates exactly one report.
- [ ] Unconfirmed or incomplete tool request creates no report.
- [ ] Local API health, valid POST, GET, and invalid POST.
- [ ] Wrong-key or timeout fallback.
- [ ] Database failure leaves no partial report.
- [ ] Each member gives the assigned explanation.
- [ ] Total presentation time is 10 minutes or less.

## Handoff notes

- C.V. Rohini coordinates timing and owns the opening/closing.
- B. Poojitha Chowdhary owns the backend/tool and dashboard explanation.
- C. Barghavi owns the UI/documentation explanation.
- B. Keerthi records test outcomes and owns the API/failure fallback.
- Stop adding features after rehearsal. Record only observed issues and known limitations.
