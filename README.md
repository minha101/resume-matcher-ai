# Resume Matcher AI

A CPU-friendly, deterministic synthetic-data foundation for a resume/job matching project. It uses only local Python code and requires no paid API keys.

## 1. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 2. Install dependencies and generate the dataset

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:PYTHONPATH="src"; python -m matcher.data_gen --seed 42
```

For macOS/Linux, use `PYTHONPATH=src python -m matcher.data_gen --seed 42`.

The generator writes:
- `data/synthetic/candidates.jsonl` — 300 candidates
- `data/synthetic/jobs.jsonl` — 60 job postings
- `data/synthetic/applications.jsonl` — 1,200 application outcomes

The timestamps use a fixed UTC six-month window beginning 2026-01-01. The fixed base date, local seeded RNG, stable field ordering and JSON serialization make repeated outputs byte-identical for the same Python-compatible data model and seed. No current-time values or external services are used.

## 3. Run the tests

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH="src"; pytest -q
```

**macOS / Linux:**
```bash
PYTHONPATH=src pytest -q
```

The tests verify seed=42 reproducibility, required counts, record schemas and JSONL output.

## Repository layout

```text
resume-matcher-ai/
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py
│   ├── taxonomy/
│   ├── ranking/
│   ├── safety/
│   └── api/
├── tests/test_data_gen.py
├── data/synthetic/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Git workflow and pull request

Create the feature branch, commit the bootstrap, and push it:

```bash
git switch -c feat/w1-repo-bootstrap
git add .
git commit -m "feat: bootstrap deterministic synthetic dataset"
git push -u origin feat/w1-repo-bootstrap
```

Then open a pull request on GitHub from `feat/w1-repo-bootstrap` into the repository's default branch. Review the diff and checks, then merge the PR when approved.

## Data realism notes

Profiles include fresh graduates and experienced candidates, varied cities, empty/sparse skill lists, inconsistent casing/whitespace, and aliases such as `Node.js` / `NodeJS`. Application pairs are unique; `shortlisted` is binary. All data is synthetic and must not be interpreted as real candidate information.
