"""Deterministic synthetic data generator for Resume Matcher AI."""

from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

CITIES = [
    "Lahore", "Karachi", "Islamabad", "Rawalpindi", "Peshawar",
    "Faisalabad", "Multan", "Quetta", "Hyderabad", "Remote",
]
SKILLS = [
    "Python", "python ", "PYTHON", "Java", "JavaScript", "Node.js",
    "NodeJS", "React", "SQL", "PostgreSQL", "FastAPI", "Django",
    "Machine Learning", "scikit-learn", "Docker", "Git", "AWS",
    "HTML", "CSS", "TypeScript", "Pandas", "NumPy",
]
JOB_TITLES = [
    "Junior Python Developer", "Backend Engineer", "Frontend Developer",
    "Machine Learning Engineer", "Data Analyst", "Full Stack Developer",
    "AI Engineer", "DevOps Associate", "Software Engineer", "API Developer",
]
BASE_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)
SPAN_DAYS = 182  # A fixed six-month window; no wall-clock dependency.


def _iso_timestamp(rng: random.Random) -> str:
    seconds = rng.randrange(SPAN_DAYS * 24 * 60 * 60)
    return (BASE_TIME + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


def generate_dataset(seed: int = 42) -> dict[str, list[dict[str, Any]]]:
    """Return candidates, jobs and application outcomes deterministically."""
    rng = random.Random(seed)

    candidates: list[dict[str, Any]] = []
    for i in range(1, 301):
        years_exp = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12],
            weights=[24, 14, 12, 10, 9, 8, 7, 5, 4, 4, 3],
            k=1,
        )[0]
        skill_count = rng.choices([0, 1, 2, 3, 4, 5, 6, 7], weights=[5, 8, 12, 18, 20, 17, 12, 8], k=1)[0]
        raw_skills = rng.sample(SKILLS, k=min(skill_count, len(SKILLS)))
        if raw_skills and rng.random() < 0.22:
            raw_skills.append(rng.choice(raw_skills).swapcase())
        city = rng.choice(CITIES)
        skill_text = ", ".join(raw_skills) if raw_skills else "Skills not specified"
        resume_text = (
            f"Candidate profile {i}. Based in {city}. "
            f"Experience: {years_exp} years. Skills mentioned: {skill_text}. "
            "Interested in learning and contributing to software projects."
        )
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })

    jobs: list[dict[str, Any]] = []
    for i in range(1, 61):
        required_count = rng.randint(2, 4)
        required = rng.sample(SKILLS, k=required_count)
        preferred_pool = [skill for skill in SKILLS if skill not in required]
        preferred = rng.sample(preferred_pool, k=rng.randint(1, 3))
        jobs.append({
            "job_id": f"J{i:03d}",
            "title": f"{rng.choice(JOB_TITLES)} ({i:02d})",
            "required_skills": required,
            "preferred_skills": preferred,
            "created_at": _iso_timestamp(rng),
        })

    # 1,200 distinct candidate/job pairs, sampled reproducibly.
    pairs = rng.sample(
        [(candidate["candidate_id"], job["job_id"]) for candidate in candidates for job in jobs],
        k=1200,
    )
    outcomes: list[dict[str, Any]] = []
    for candidate_id, job_id in pairs:
        outcomes.append({
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": _iso_timestamp(rng),
            "shortlisted": rng.choices([0, 1], weights=[72, 28], k=1)[0],
        })

    return {"candidates": candidates, "jobs": jobs, "applications": outcomes}


def write_jsonl(records: list[dict[str, Any]], path: Path) -> None:
    """Write stable, UTF-8 JSONL with one record per line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def generate_files(output_dir: str | Path = "data/synthetic", seed: int = 42) -> dict[str, int]:
    """Generate all three JSONL files and return their record counts."""
    output = Path(output_dir)
    dataset = generate_dataset(seed=seed)
    filenames = {
        "candidates": "candidates.jsonl",
        "jobs": "jobs.jsonl",
        "applications": "applications.jsonl",
    }
    for key, filename in filenames.items():
        write_jsonl(dataset[key], output / filename)
    return {key: len(records) for key, records in dataset.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic synthetic resume-matching data.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", default="data/synthetic")
    args = parser.parse_args()
    counts = generate_files(args.output_dir, args.seed)
    print(f"Generated data in {args.output_dir}: " + ", ".join(f"{key}={value}" for key, value in counts.items()))


if __name__ == "__main__":
    main()
