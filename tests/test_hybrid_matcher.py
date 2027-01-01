import pytest
from src.matcher.ranking.hybrid_matcher import (
    calculate_mandatory_skill_coverage,
    calculate_preferred_skill_coverage,
    calculate_text_similarity,
    calculate_experience_alignment,
    calculate_hybrid_score,
    validate_config,
    rank_candidate_for_job,
    rank_candidates_for_job,
)

def test_mandatory_full_skill_match():
    result = calculate_mandatory_skill_coverage(
        "Python developer with React experience",
        ["Python", "React"]
    )

    assert result["coverage"] == 1.0
    assert result["matched_skills"] == ["python", "react"]
    assert result["missing_skills"] == []


def test_mandatory_partial_skill_match():
    result = calculate_mandatory_skill_coverage(
        "Python developer",
        ["Python", "React"]
    )

    assert result["coverage"] == 0.5
    assert result["matched_skills"] == ["python"]
    assert result["missing_skills"] == ["react"]


def test_mandatory_empty_skills():
    result = calculate_mandatory_skill_coverage(
        "Python developer",
        []
    )

    assert result["coverage"] == 0.0
    assert result["matched_skills"] == []
    assert result["missing_skills"] == []


def test_preferred_full_skill_match():
    result = calculate_preferred_skill_coverage(
        "Python developer with SQL and Docker",
        ["SQL", "Docker"]
    )

    assert result["coverage"] == 1.0
    assert result["matched_skills"] == ["docker", "sql"]

    assert result["missing_skills"] == []


def test_preferred_no_skills():
    result = calculate_preferred_skill_coverage(
        "Python developer",
        None
    )

    assert result["coverage"] is None
    assert result["matched_skills"] == []
    assert result["missing_skills"] == []


def test_text_similarity_related_content():
    result = calculate_text_similarity(
        "Python machine learning engineer",
        "Python machine learning projects"
    )

    assert result > 0.0
    assert result <= 1.0


def test_text_similarity_unrelated_content():
    result = calculate_text_similarity(
        "Python machine learning engineer",
        "Cooking food recipes"
    )

    assert result == 0.0


def test_text_similarity_empty_input():
    result = calculate_text_similarity(
        "",
        "Python developer"
    )

    assert result == 0.0

def test_experience_meets_requirement():
    result = calculate_experience_alignment(3, 2)
    assert result == 1.0


def test_experience_below_requirement():
    result = calculate_experience_alignment(1, 2)
    assert result == 0.5


def test_experience_no_requirement():
    result = calculate_experience_alignment(3, None)
    assert result == 0.5


def test_experience_missing_candidate():
    result = calculate_experience_alignment(None, 2)
    assert result == 0.0


def test_experience_zero_requirement():
    result = calculate_experience_alignment(0, 0)
    assert result == 1.0

def test_hybrid_score_normal():
    result = calculate_hybrid_score(0.8, 0.6, 0.7, 1.0)

    assert result["final_score"] == 76.5


def test_hybrid_score_without_preferred_skills():
    result = calculate_hybrid_score(0.8, None, 0.7, 1.0)

    assert result["final_score"] == 80.62
    assert "preferred_skill_coverage" not in result["applied_weights"]


def test_hybrid_score_mandatory_cap():
    result = calculate_hybrid_score(0.2, 1.0, 1.0, 1.0)

    assert result["final_score"] == 55.0

def valid_test_config():
    return {
        "weights": {
            "mandatory_skill_coverage": 0.55,
            "preferred_skill_coverage": 0.20,
            "text_similarity": 0.15,
            "experience_alignment": 0.10,
        },
        "mandatory_skill_minimum_coverage": 0.50,
        "mandatory_skill_score_cap": 55.0,
        "default_experience_alignment": 0.5,
    }


def test_valid_config_accepted():
    config = valid_test_config()
    result = validate_config(config)
    assert result == config


def test_invalid_weight_sum_rejected():
    config = valid_test_config()
    config["weights"]["text_similarity"] = 0.30

    try:
        validate_config(config)
        assert False, "Invalid weight sum should raise ValueError"
    except ValueError:
        pass


def test_missing_weight_rejected():
    config = valid_test_config()
    del config["weights"]["text_similarity"]

    try:
        validate_config(config)
        assert False, "Missing weight should raise ValueError"
    except ValueError:
        pass


def test_invalid_score_cap_rejected():
    config = valid_test_config()
    config["mandatory_skill_score_cap"] = 150

    try:
        validate_config(config)
        assert False, "Invalid score cap should raise ValueError"
    except ValueError:
        pass


def test_rank_candidate_for_job():
    result = rank_candidate_for_job(
        resume_text=(
            "Python developer with machine learning, "
            "PyTorch, SQL and model evaluation experience."
        ),
        job_description=(
            "Machine Learning Engineer requiring Python, "
            "PyTorch and model evaluation."
        ),
        mandatory_skills=["Python", "PyTorch", "model evaluation"],
        preferred_skills=["SQL", "Docker"],
        candidate_experience_years=1,
        min_experience_years=2,
    )

    assert 0 <= result["final_score"] <= 100
    assert result["mandatory_skill_coverage"]["coverage"] == 1.0
    assert result["preferred_skill_coverage"]["coverage"] == 0.5
    assert result["experience_alignment"] == 0.5
    assert "component_scores" in result
    assert "applied_weights" in result


def test_rank_candidates_for_job():
    candidates = [
        {
            "pair_id": "C-002",
            "resume": "Python developer with basic SQL knowledge.",
            "candidate_experience_years": 1,
            "min_experience_years": None
        },
        {
            "pair_id": "C-001",
            "resume": (
                "Python developer with SQL, FastAPI, "
                "PostgreSQL and backend development experience."
            ),
            "candidate_experience_years": 2,
            "min_experience_years": None
        }
    ]

    result = rank_candidates_for_job(
        job_description=(
            "Python Backend Engineer requiring Python, "
            "FastAPI and PostgreSQL."
        ),
        mandatory_skills=["Python", "FastAPI", "PostgreSQL"],
        candidates=candidates
    )

    assert len(result) == 2
    assert result[0]["rank"] == 1
    assert result[1]["rank"] == 2

    assert result[0]["pair_id"] == "C-001"
    assert result[0]["final_score"] >= result[1]["final_score"]

    assert "component_scores" in result[0]
    assert "mandatory_skill_coverage" in result[0]

def test_rank_candidates_empty_list():
    result = rank_candidates_for_job(
        job_description="Python Backend Engineer",
        mandatory_skills=["Python"],
        candidates=[]
    )

    assert result == []

def test_rank_candidates_duplicate_pair_id():
    candidates = [
        {
            "pair_id": "C-001",
            "resume": "Python developer."
        },
        {
            "pair_id": "C-001",
            "resume": "Backend developer with SQL."
        }
    ]

    with pytest.raises(ValueError, match="Duplicate pair_id"):
        rank_candidates_for_job(
            job_description="Python Backend Engineer",
            mandatory_skills=["Python"],
            candidates=candidates
        )

def test_rank_candidates_missing_required_field():
    candidates = [
        {
            "pair_id": "C-001"
        }
    ]

    with pytest.raises(ValueError, match="missing required fields"):
        rank_candidates_for_job(
            job_description="Python Backend Engineer",
            mandatory_skills=["Python"],
            candidates=candidates
        )

def test_rank_candidates_invalid_candidate_type():
    candidates = [
        "Python developer"
    ]

    with pytest.raises(
        ValueError,
        match="Each candidate must be a dictionary"
    ):
        rank_candidates_for_job(
            job_description="Python Backend Engineer",
            mandatory_skills=["Python"],
            candidates=candidates
        )

def test_rank_candidates_deterministic_tie_breaking():
    candidates = [
        {
            "pair_id": "C-002",
            "resume": "Python developer with SQL experience."
        },
        {
            "pair_id": "C-001",
            "resume": "Python developer with SQL experience."
        }
    ]

    result = rank_candidates_for_job(
        job_description="Python developer with SQL experience.",
        mandatory_skills=["Python", "SQL"],
        candidates=candidates
    )

    assert result[0]["final_score"] == result[1]["final_score"]
    assert result[0]["pair_id"] == "C-001"
    assert result[1]["pair_id"] == "C-002"
    assert result[0]["rank"] == 1
    assert result[1]["rank"] == 2

def test_rank_candidates_experience_handling():
    candidates = [
        {
            "pair_id": "C-001",
            "resume": "Python developer with SQL experience.",
            "candidate_experience_years": 1,
            "min_experience_years": 3
        },
        {
            "pair_id": "C-002",
            "resume": "Python developer with SQL experience.",
            "candidate_experience_years": 3,
            "min_experience_years": 3
        }
    ]

    result = rank_candidates_for_job(
        job_description="Python developer with SQL experience.",
        mandatory_skills=["Python", "SQL"],
        candidates=candidates
    )

    assert result[0]["pair_id"] == "C-002"
    assert result[0]["experience_alignment"] > result[1]["experience_alignment"]

def test_rank_candidates_explainability_fields():
    candidates = [
        {
            "pair_id": "C-001",
            "resume": "Python developer with SQL and FastAPI experience."
        }
    ]

    result = rank_candidates_for_job(
        job_description="Python Backend Engineer with FastAPI.",
        mandatory_skills=["Python", "FastAPI"],
        preferred_skills=["SQL"],
        candidates=candidates
    )

    candidate = result[0]

    assert "final_score" in candidate
    assert "component_scores" in candidate
    assert "applied_weights" in candidate
    assert "mandatory_skill_coverage" in candidate
    assert "preferred_skill_coverage" in candidate
    assert "text_similarity" in candidate
    assert "experience_alignment" in candidate
    assert "rank" in candidate

def test_rank_candidates_invalid_config():
    invalid_config = {
        "weights": {
            "mandatory_skill_coverage": 0.50,
            "preferred_skill_coverage": 0.20,
            "text_similarity": 0.15,
            "experience_alignment": 0.10
        },
        "mandatory_skill_minimum_coverage": 0.50,
        "mandatory_skill_score_cap": 55.0,
        "default_experience_alignment": 0.5
    }

    with pytest.raises(ValueError):
        rank_candidates_for_job(
            job_description="Python Backend Engineer",
            mandatory_skills=["Python"],
            candidates=[
                {
                    "pair_id": "C-001",
                    "resume": "Python developer."
                }
            ],
            config=invalid_config
        )