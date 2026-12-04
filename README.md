# PropertyIQ — AI-powered employee quiz builder

Independent prototype for the 99 Group AI Aptitude Challenge, Section 2, Option C. Not an official 99 Group product.

## Problem and solution
Learning teams need reusable property knowledge quizzes. PropertyIQ accepts a topic, difficulty, language, question count (3–10), and optional verified reference notes. It sends an actual system and user prompt to an OpenAI model and requests structured JSON. Python validates the returned quiz, retries once for malformed or invalid output, and renders a learner quiz with deterministic scoring and feedback. Trainers can inspect the answer key and export JSON or CSV. A pre-generated example is included so the quiz experience can be explored without an API key; it does not simulate live generation.

## Workflow
```mermaid
flowchart TD
    A[Topic and quiz settings] --> B[Validate input and render prompts]
    B --> C[OpenAI API with JSON schema]
    C --> D[Validate question count options and answer indices]
    D -->|Valid| E[Streamlit quiz]
    D -->|Invalid| F[Retry once with validation feedback]
    F --> G[Validate retry]
    G -->|Valid| E
    G -->|Invalid| H[Show error]
    E --> I[Score and explanations]
    E --> J[JSON and CSV export]
```

## Run on Windows PowerShell
Python 3.10+ recommended. From this repository folder:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```
Open the local URL printed by Streamlit. Click **Load example quiz** to test without any credentials.

To generate a new quiz with a live model, stop the app, set the API key in your current shell and restart:

```powershell
$env:OPENAI_API_KEY = "YOUR_OWN_KEY"
$env:OPENAI_MODEL = "gpt-4.1-mini"
.venv\Scripts\python.exe -m streamlit run app.py
```
Use a real key from your own API account with available quota. Do not commit it to GitHub. ChatGPT subscription and API billing are separate. The default model is configurable; choose a model compatible with Chat Completions structured outputs. On macOS/Linux use `python3 -m venv .venv`, `.venv/bin/python`, and `export OPENAI_API_KEY=...`.

## Prompts and sample
- [Actual prompt templates and example](PROMPTS.md)
- [Sample quiz (JSON)](examples/property_agent_skills.json)
- [Sample quiz (CSV)](examples/property_agent_skills.csv)

Sample provenance: the five-question sample was generated with assistance from ChatGPT (GPT-6.2) for this prototype, saved in the required schema and validated locally. It is not a recorded response from the configured gpt-4.1-mini API. Live mode uses gpt-4.1-mini by default for structured output and a cost-conscious text generation workflow.

## Testing
```powershell
python -m unittest discover -s tests -v
```
See [recorded unit test output](examples/test_results.txt). Fourteen tests passed during preparation. Mock API tests cover success, malformed JSON followed by successful retry, and exhausted retries. Other tests cover incorrect counts, duplicate questions/options, invalid answer indices, empty topics, scoring, unanswered questions, and CSV export/formula injection. Both Python source files passed syntax compilation. These are local unit tests with mocked model calls, not evidence of a live API call or browser end-to-end test. Streamlit was not installed in the preparation environment, and no API credential was provided; those checks remain for the applicant.

### Manual acceptance tests to run before submitting
1. Load the example, answer B/D/A/C/B, submit; expect 5/5.
2. Load again, submit without all answers; expect a warning. Check that old quiz answers are reset.
3. Export JSON and CSV; check that both contain all five questions and correct answer keys.
4. Enter a different topic, set a valid API key, generate three questions and verify that all questions are relevant, correct, nonduplicate and have one clear answer. Record the model, topic, actual output, and any issues.
5. Check missing or invalid API credentials and verify that the app reports an error without displaying secrets.
6. Check the public GitHub repository while signed out and make sure sample output, prompts and source files are visible.

## Limitations and next improvements
- Structural validation does not establish factual accuracy. Human training owners should review questions before use; the reference notes field is not automatic web retrieval or RAG. Current market statistics and legal/regulatory questions need verified source notes.
- Example mode is a fixed sample, not offline AI generation.
- A single session shares trainer and learner views; no user accounts, role-based access control or persistent analytics. A production version would separate these views and save approved quizzes and results.
- Live API/browser tests have not been run in the preparation environment. Before publishing as a completed assessment, run them locally and describe actual issues and changes in your own words.
- AI-assisted code and content; review, run and understand the implementation before submission.

## Files
`app.py` — Streamlit interface; `quiz_engine.py` — prompt generation, API integration, validation, grading and CSV export; `tests/` — local tests; `examples/` — sample outputs and test results.
