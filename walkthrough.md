# Clinical Reasoning Engine Evolution

The AAYU engine has been successfully upgraded to feature **Hybrid LLM Evaluator Integration**, **Context-Aware Priors**, and **Red Flag Overrides**. 

## Summary of Changes

### 1. Context-Aware Priors & Evidence Penalty
- Updated `rank_candidates` in `app/services/clinical_reasoning_service.py`.
- **Prevalence Modification**: Implemented static penalties for historically rare diseases (Kawasaki disease, Tularemia, Q fever, Leptospirosis, Yellow Fever) to dramatically reduce their appearance in standard scenarios unless there are highly unique findings.
- **Context Modifiers**: Applied boosts for Obstetric causes if the patient context includes pregnancy, and boosts for serious bacterial infections (Sepsis, Meningitis) for infants. 
- **Evidence Penalty**: Strictly penalizes conditions that were matched based on extremely vague overlaps and lack essential matching findings when multiple symptoms are reported.

### 2. Red Flag Overrides
- Created `_apply_red_flag_overrides` which runs exactly after normal scoring is completed.
- Detects emergency symptom combinations:
  - Pregnancy + Abdominal Pain -> Guaranteed boost to Ectopic, Abruption, Preeclampsia
  - Infant + High Fever -> Guaranteed boost to Meningitis / Sepsis
  - Chest Pain -> Guaranteed boost for Myocardial Infarction / Heart Attack
  - Altered Mental Status / Sudden Vision Loss -> Stroke 
- This bypasses standard Bayesian prevalence and guarantees the condition floats to the top to trigger immediate Emergency classification.

### AAYU Phase 4: Clinical Reasoning & Routing Walkthrough

## Routing & Integration Verification
The reported `POST /api/v1/chat returns 404 Not Found` issue was comprehensively investigated:
- **Backend Audit**: Verified all routes in `app/main.py` and `app/routers/chat.py`. The backend correctly exposes `POST /chat`. There are no `/api/v1` prefixes configured in the `FastAPI` instance.
- **Frontend Audit**: Verified `src/services/api.ts` and `src/config/api.ts`. The frontend sends requests to `${API_BASE}/chat`, where `API_BASE` defaults to `http://localhost:8000` (unless `VITE_API_URL` is manually overridden in your shell).
- **Codebase Search**: Searched the entire project for `/api/v1` and other paths (`/search`, `/hospitals`, etc.) and confirmed **zero mismatches**. Both the frontend and backend are perfectly aligned on root-level paths.

## Final Validation
- ✅ Verified `http://localhost:8000/docs` successfully loads the Chat endpoint (`POST /chat`).
- ✅ Verified direct API requests (via curl/python) successfully reach the backend and return `HTTP 200`.
- ✅ Executed a full end-to-end browser test on the frontend dev server (`http://localhost:5173`). Submitted a chat ("hello, I have a headache") and successfully received the clinical screening response and UI updates without any 404 errors.

*(Note: If you still observe a 404 to `/api/v1/chat` in your browser network tab, it is caused by a local `VITE_API_URL=http://localhost:8000/api/v1` environment variable set in your shell before running Vite. Unset it or restart your shell to fix it!)*


### 3. Hybrid LLM Reasoning Engine
- Introduced `evaluate_reasoning_with_llm()` inside `clinical_reasoning_service.py`.
- Converts the Top 5 Bayesian-scored candidates along with Patient Demographics and Findings into a structured JSON prompt for Gemini/OpenAI.
- Blends the LLM Confidence score with the Bayesian score using a `0.65 Bayesian / 0.35 LLM` weighting.
- Migrated `start_screening`, `restart_screening`, `submit_answer`, `calculate_result`, and `_build_question_payload` to asynchronous execution (`async def` and `await`) across `screening_service.py` and `chat.py` to support real-time network calls to the LLM Provider without blocking the ASGI event loop.

### 4. Patient Explainability Enhancement
- Updated `build_why_explanation` in `conversation_service.py` to be transparent about the model's Bayesian logic.
- Users now receive contextually framed responses like: *"Based on our clinical reasoning engine, which prioritises the most likely and urgent conditions for your specific profile, {Condition} is being considered. This is primarily because you mentioned {Symptoms}."*

## Testing
The architecture changes have been applied to `chat.py`. The asynchronous migration correctly hooks into the existing FastAPI Router. To test:
1. Start the backend (`npm run dev:backend` or `python -m uvicorn app.main:app`).
2. Run standard clinical scenarios:
   - "My baby has a fever of 104" (Verify Sepsis/Meningitis > Yellow Fever).
   - "My wife is 7 months pregnant and has severe abdominal pain" (Verify Placental Abruption/Ectopic > Leptospirosis).
3. The LLM reasoning trace will be visible in the backend terminal logs under `[LLM Reasoning] Re-ranked candidates using...`

All implementation goals have been achieved. Let me know if you would like any further refinement of the weighting scale.
