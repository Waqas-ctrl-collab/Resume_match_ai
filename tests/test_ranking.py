from src.matcher.ranking.baseline import (
    calculate_skill_score,
    rank_jobs,
    rank_candidates_for_job
)


def test_full_skill_match():
    result = calculate_skill_score(
        "I know Python and React",
        ["python", "react"]
    )

    assert result["score"] == 1.0
    assert result["matched_skills"] == ["python", "react"]
    assert result["missing_skills"] == []


def test_partial_skill_match():
    result = calculate_skill_score(
        "I know Python",
        ["python", "react"]
    )

    assert result["score"] == 0.5
    assert result["matched_skills"] == ["python"]
    assert result["missing_skills"] == ["react"]


def test_no_skill_match():
    result = calculate_skill_score(
        "I know Java",
        ["python", "react"]
    )

    assert result["score"] == 0.0
    assert result["matched_skills"] == []


def test_empty_required_skills():
    result = calculate_skill_score(
        "I know Python",
        []
    )

    assert result["score"] == 0.0


def test_jobs_ranking():
    jobs = [
        {
            "job_id": 1,
            "title": "Python Developer",
            "required_skills": ["python", "react", "sql"]
        },
        {
            "job_id": 2,
            "title": "Python and React Developer",
            "required_skills": ["python", "react"]
        },
        {
            "job_id": 3,
            "title": "Java Developer",
            "required_skills": ["java"]
        }
    ]

    results = rank_jobs(
        "I know Python and React",
        jobs
    )

    assert results[0]["job_id"] == 2
    assert results[0]["score"] == 1.0
    assert results[1]["job_id"] == 1
    assert results[2]["job_id"] == 3


def test_python_alias_normalization():
    result = calculate_skill_score(
        "I know Python",
        ["python3"]
    )
    assert result["score"] == 1.0
    assert result["matched_skills"] == ["python"]


def test_sklearn_alias_normalization():
    result = calculate_skill_score(
        "I use scikit-learn",
        ["sklearn"]
    )
    assert result["score"] == 1.0
    assert result["matched_skills"] == ["scikit-learn"]


def test_nodejs_alias_normalization():
    result = calculate_skill_score(
        "I develop applications using Node.js",
        ["nodejs"]
    )
    assert result["score"] == 1.0
    assert result["matched_skills"] == ["nodejs"]


def test_react_alias_normalization():
    result = calculate_skill_score(
        "I build interfaces using React.js",
        ["reactjs"]
    )
    assert result["score"] == 1.0
    assert result["matched_skills"] == ["react"]



def test_rank_candidates_for_job():
    candidates = [
        {
            "pair_id": "C1",
            "resume": "I know Python, React and SQL",
            "relevance_score": 3
        },
        {
            "pair_id": "C2",
            "resume": "I know Python and React",
            "relevance_score": 2
        },
        {
            "pair_id": "C3",
            "resume": "I know Java",
            "relevance_score": 0
        }
    ]

    results = rank_candidates_for_job(
        "Python Developer",
        ["Python", "React", "SQL"],
        candidates
    )

    assert results[0]["pair_id"] == "C1"
    assert results[0]["score"] == 1.0

    assert results[1]["pair_id"] == "C2"
    assert results[1]["score"] == 0.6667

    assert results[2]["pair_id"] == "C3"
    assert results[2]["score"] == 0.0
