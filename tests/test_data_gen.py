from matcher.data_gen import generate_dataset, generate_files


def test_seed_42_is_reproducible():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2


def test_required_record_counts():
    data = generate_dataset(seed=42)
    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["applications"]) == 1200


def test_schema_and_six_month_timestamps():
    data = generate_dataset(seed=42)
    assert set(data["candidates"][0]) == {
        "candidate_id", "city", "years_exp", "raw_skills", "resume_text"
    }
    assert set(data["jobs"][0]) == {
        "job_id", "title", "required_skills", "preferred_skills", "created_at"
    }
    assert set(data["applications"][0]) == {
        "candidate_id", "job_id", "applied_at", "shortlisted"
    }
    assert all(row["shortlisted"] in (0, 1) for row in data["applications"])


def test_jsonl_files_are_created(tmp_path):
    counts = generate_files(tmp_path, seed=42)
    assert counts == {"candidates": 300, "jobs": 60, "applications": 1200}
    assert (tmp_path / "candidates.jsonl").read_text(encoding="utf-8").count("\n") == 300
    assert (tmp_path / "jobs.jsonl").read_text(encoding="utf-8").count("\n") == 60
    assert (tmp_path / "applications.jsonl").read_text(encoding="utf-8").count("\n") == 1200



def test_jsonl_bytes_are_identical_across_runs(tmp_path):
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"
    generate_files(first_dir, seed=42)
    generate_files(second_dir, seed=42)

    for filename in ("candidates.jsonl", "jobs.jsonl", "applications.jsonl"):
        first_bytes = (first_dir / filename).read_bytes()
        second_bytes = (second_dir / filename).read_bytes()
        assert first_bytes == second_bytes
