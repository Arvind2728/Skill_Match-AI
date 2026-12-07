# SkillMatch — Intelligent Resume & Job Analyzer

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![SQLite](https://img.shields.io/badge/database-SQLite-07405e) ![License](https://img.shields.io/badge/license-MIT-green)

An explainable, local-first career intelligence application that compares a resume against a job description using skill extraction and TF-IDF cosine similarity. Built as a computer science final-year project starter, with an end-to-end web interface, JSON API, SQLite persistence and automated tests.

## Features

- Paste resume and job description text or import UTF-8 `.txt` files.
- Extract technical skills from a curated alias dictionary across six categories.
- Compare documents with TF-IDF and cosine similarity.
- Show matched, missing and additional skills, category coverage, shared keywords and actionable suggestions.
- Save, revisit and delete reports in a local SQLite database; export reports as JSON.
- Responsive frontend, input validation, example data and local-only API.
- No external AI service, network calls, account or API key required at runtime.

## Quick start

Requirements: Python 3.10+ and a modern web browser. No third-party Python packages are needed.

```bash
python app.py
```

On Windows, `py app.py` also works. On macOS/Linux, use `python3 app.py` if needed.

Open **http://127.0.0.1:8000** in your browser. Select **Try sample analysis**, then **Analyze match**. Press Ctrl+C in the terminal to stop the server.

If port 8000 is occupied:

```bash
python app.py --port 8080
```

## Architecture

```mermaid
flowchart LR
  A[Browser: HTML CSS JS] -->|JSON HTTP| B[Python local API]
  B --> C[Skill extraction]
  B --> D[TF-IDF cosine similarity]
  C --> E[Explainable match report]
  D --> E
  E --> B
  B -->|Optional save| F[(SQLite)]
```

## Methodology

1. Normalize whitespace and case; detect canonical skills through boundary-aware alias matching.
2. Skill coverage = number of matched catalogued job skills / number of catalogued job skills.
3. Tokenize both documents and remove common stop words. Use sublinear TF = 1 + ln(count) and smoothed IDF = ln((1 + N)/(1 + document frequency)) + 1, where N = 2.
4. Compute cosine similarity of the TF-IDF vectors; return zero when either vector is empty.
5. Match index = 100 × (0.7 × coverage + 0.3 × similarity). If no job skills are detected, use similarity alone and mark coverage unavailable.

The weights are design choices, not learned or clinically validated parameters. The result is a heuristic measure of textual alignment, not a real ATS score, hiring prediction or proof of competence.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/demo` | Retrieve fictional sample documents |
| POST | `/api/analyze` | Analyze `resume`, `job`, optional `title` and boolean `save` |
| GET | `/api/reports` | Retrieve the latest 100 stored reports |
| DELETE | `/api/reports/{id}` | Delete a saved report |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"resume":"Student experienced in Python and SQL", "job":"Seeking Python and SQL developer with Docker", "save":false}'
```

## Tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same tests on push and pull requests.

## Project structure

```text
app.py                    Local HTTP server and JSON API
skillmatch/engine.py       NLP and scoring logic
skillmatch/storage.py      SQLite report persistence
static/                   HTML, CSS, JavaScript
examples/                 Fictional demo inputs
tests/                    Unit and integration tests
docs/                     Project documentation
.github/workflows/        Continuous integration
```

## Privacy and limitations

The server binds only to loopback. It is a student project, not a production-grade public server. Raw resume/job text is not stored in SQLite, but derived keywords, skill names, and user-supplied titles are stored when saving is enabled; they may still reveal personal information. Delete stored reports through the UI or remove the database after stopping the application. Do not expose this server to the internet. Do not use it to make hiring decisions.

This prototype does not parse PDF or DOCX, evaluate experience duration, understand negation, infer synonyms beyond its catalog, or distinguish required from desirable skills. TF-IDF is lexical rather than semantic. The dictionary is primarily English and technical. Resume text can contain skill names without proving proficiency. The sample documents are fictional.

## Final-year extension ideas

Evaluate extraction against manually labeled samples, improve the skill dictionary, distinguish required vs. preferred qualifications, implement PDF parsing and compare lexical methods with a semantic model. See [project guide](docs/PROJECT_GUIDE.md) for a suggested evaluation plan and viva topics.

## Publish on GitHub

Create a new empty repository called `skillmatch`. From this project directory:

```bash
git init
git add .
git commit -m "Build SkillMatch resume analysis application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/skillmatch.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. Review your college's rules on AI-assisted work, understand and extend the code, and describe your own contributions accurately before submitting it.

## License

MIT. See [LICENSE](LICENSE).
