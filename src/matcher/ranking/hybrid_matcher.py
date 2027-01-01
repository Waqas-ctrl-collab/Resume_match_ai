import re
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.matcher.ranking.baseline import normalize_required_skills
from src.matcher.taxonomy.normalizer import extract_skills


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "hybrid_matcher.json"

EXPECTED_WEIGHTS = {
    "mandatory_skill_coverage",
    "preferred_skill_coverage",
    "text_similarity",
    "experience_alignment"
}

def validate_config(config: dict) -> dict:
    """Validate hybrid matcher configuration."""

    if not isinstance(config, dict):
        raise ValueError("Config must be a dictionary.")

    weights = config.get("weights")

    if not isinstance(weights, dict) or set(weights) != EXPECTED_WEIGHTS:
        raise ValueError("Config must contain all four expected weights.")

    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not 0 <= value <= 1
        for value in weights.values()
    ):
        raise ValueError("Every weight must be between 0 and 1.")

    if not abs(sum(weights.values()) - 1.0) < 1e-9:
        raise ValueError("Hybrid matcher weights must sum to 1.0.")

    threshold = config.get("mandatory_skill_minimum_coverage")
    score_cap = config.get("mandatory_skill_score_cap")
    default_experience = config.get("default_experience_alignment")

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not 0 <= threshold <= 1
    ):
        raise ValueError("Mandatory coverage threshold must be between 0 and 1.")

    if (
        isinstance(score_cap, bool)
        or not isinstance(score_cap, (int, float))
        or not 0 <= score_cap <= 100
    ):
        raise ValueError("Mandatory score cap must be between 0 and 100.")

    if (
        isinstance(default_experience, bool)
        or not isinstance(default_experience, (int, float))
        or not 0 <= default_experience <= 1
    ):
        raise ValueError("Default experience alignment must be between 0 and 1.")

    return config


def load_config(config_path: str | Path = DEFAULT_CONFIG_PATH) -> dict:
    """Load and validate hybrid matcher configuration."""

    config_path = Path(config_path)

    try:
        with config_path.open("r", encoding="utf-8-sig") as file:
            config = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to load hybrid config: {exc}") from exc

    return validate_config(config)



def calculate_mandatory_skill_coverage(
    resume_text: str,
    mandatory_skills: list[str]
) -> dict:
    """Calculate normalized mandatory skill coverage."""

    normalized_required = normalize_required_skills(mandatory_skills)

    if not normalized_required:
        return {
            "coverage": 0.0,
            "matched_skills": [],
            "missing_skills": []
        }

    candidate_skills = set(
        extract_skills(resume_text)["canonical_skills"]
    )

    for skill in normalized_required:
        if skill not in candidate_skills:
            pattern = rf"(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])"

            if re.search(pattern, resume_text, flags=re.IGNORECASE):
                candidate_skills.add(skill)

    matched_skills = sorted(candidate_skills & normalized_required)
    missing_skills = sorted(normalized_required - candidate_skills)

    coverage = len(matched_skills) / len(normalized_required)

    return {
        "coverage": round(coverage, 4),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


def calculate_preferred_skill_coverage(
    resume_text: str,
    preferred_skills: list[str] | None
) -> dict:
    """Calculate preferred skill coverage when preferences are available."""

    if not preferred_skills:
        return {
            "coverage": None,
            "matched_skills": [],
            "missing_skills": []
        }

    normalized_preferred = normalize_required_skills(preferred_skills)

    candidate_skills = set(
        extract_skills(resume_text)["canonical_skills"]
    )

    matched_skills = sorted(candidate_skills & normalized_preferred)
    missing_skills = sorted(normalized_preferred - candidate_skills)

    coverage = len(matched_skills) / len(normalized_preferred)

    return {
        "coverage": round(coverage, 4),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


def calculate_text_similarity(
    job_description: str,
    resume_text: str
) -> float:
    """Calculate TF-IDF cosine similarity between job and resume."""

    if not job_description.strip() or not resume_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english"
    )

    try:
        vectors = vectorizer.fit_transform([
            job_description,
            resume_text
        ])
    except ValueError:
        return 0.0

    similarity = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )[0][0]

    return round(float(similarity), 4)

def calculate_experience_alignment(
    candidate_experience_years: float | None,
    min_experience_years: float | None,
    default_alignment: float = 0.5
) -> float:
    """Calculate candidate experience alignment with job requirements."""

    if (
        isinstance(default_alignment, bool)
        or not isinstance(default_alignment, (int, float))
        or not 0 <= default_alignment <= 1
):
        raise ValueError("Default alignment must be between 0 and 1.")

    if min_experience_years is None:
        return round(float(default_alignment), 4)

    if (
        isinstance(min_experience_years, bool)
        or not isinstance(min_experience_years, (int, float))
        or min_experience_years < 0
    ):
        raise ValueError("Minimum experience must be a non-negative number.")

    if candidate_experience_years is None:
        return 0.0

    if (
        isinstance(candidate_experience_years, bool)
        or not isinstance(candidate_experience_years, (int, float))
        or candidate_experience_years < 0
    ):
        raise ValueError("Candidate experience must be a non-negative number.")

    if min_experience_years == 0:
        return 1.0

    alignment = min(
        candidate_experience_years / min_experience_years,
        1.0
    )

    return round(float(alignment), 4)

def calculate_hybrid_score(
    mandatory_coverage: float,
    preferred_coverage: float | None,
    text_similarity: float,
    experience_alignment: float,
    config: dict | None = None
) -> dict:
    """Calculate normalized hybrid score with mandatory skill protection."""

    if config is None:
        config = load_config()
    else:
        config = validate_config(config)

    weights = config["weights"]

    components = {
        "mandatory_skill_coverage": mandatory_coverage,
        "preferred_skill_coverage": preferred_coverage,
        "text_similarity": text_similarity,
        "experience_alignment": experience_alignment
    }

    for name, value in components.items():
        if value is None and name == "preferred_skill_coverage":
            continue

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not 0 <= value <= 1
        ):
            raise ValueError(f"{name} must be between 0 and 1.")

    applicable_weights = {
        name: weight
        for name, weight in weights.items()
        if components[name] is not None
    }

    total_weight = sum(applicable_weights.values())

    if total_weight <= 0:
        raise ValueError("Total applicable weight must be greater than zero.")

    weighted_score = sum(
        components[name] * weight
        for name, weight in applicable_weights.items()
    )

    final_score = (weighted_score / total_weight) * 100

    if (
        mandatory_coverage
        < config["mandatory_skill_minimum_coverage"]
    ):
        final_score = min(
            final_score,
            config["mandatory_skill_score_cap"]
        )

    return {
        "final_score": round(final_score, 2),
        "component_scores": components,
        "applied_weights": {
            name: round(weight / total_weight, 4)
            for name, weight in applicable_weights.items()
        }
    }

def rank_candidate_for_job(
    resume_text: str,
    job_description: str,
    mandatory_skills: list[str],
    preferred_skills: list[str] | None = None,
    candidate_experience_years: float | None = None,
    min_experience_years: float | None = None,
    config: dict | None = None
) -> dict:
    """Generate an explainable hybrid candidate-job match."""

    if config is None:
        config = load_config()
    else:
        config = validate_config(config)

    mandatory = calculate_mandatory_skill_coverage(
        resume_text,
        mandatory_skills
    )

    preferred = calculate_preferred_skill_coverage(
        resume_text,
        preferred_skills
    )

    similarity = calculate_text_similarity(
        job_description,
        resume_text
    )

    experience = calculate_experience_alignment(
        candidate_experience_years,
        min_experience_years,
        config["default_experience_alignment"]
    )

    scoring = calculate_hybrid_score(
        mandatory["coverage"],
        preferred["coverage"],
        similarity,
        experience,
        config
    )

    return {
        **scoring,
        "mandatory_skill_coverage": mandatory,
        "preferred_skill_coverage": preferred,
        "text_similarity": similarity,
        "experience_alignment": experience
    }

def rank_candidates_for_job(
    job_description: str,
    mandatory_skills: list[str],
    candidates: list[dict],
    preferred_skills: list[str] | None = None,
    config: dict | None = None
) -> list[dict]:
    """Rank multiple candidates for one job using explainable hybrid scoring."""

    if not isinstance(job_description, str):
        raise ValueError("Job description must be a string.")

    if not isinstance(mandatory_skills, list):
        raise ValueError("Mandatory skills must be a list.")

    if not isinstance(candidates, list):
        raise ValueError("Candidates must be a list.")

    if preferred_skills is not None and not isinstance(preferred_skills, list):
        raise ValueError("Preferred skills must be a list or None.")

    if config is None:
        config = load_config()
    else:
        config = validate_config(config)

    if not candidates:
        return []

    required_fields = {"pair_id", "resume"}
    pair_ids = set()

    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("Each candidate must be a dictionary.")

        if not required_fields.issubset(candidate):
            raise ValueError("Candidate is missing required fields.")

        pair_id = candidate["pair_id"]
        resume = candidate["resume"]

        if not isinstance(pair_id, str) or not pair_id.strip():
            raise ValueError("Candidate pair_id must be a non-empty string.")

        if pair_id in pair_ids:
            raise ValueError(f"Duplicate pair_id: {pair_id}")

        pair_ids.add(pair_id)

        if not isinstance(resume, str):
            raise ValueError("Candidate resume must be a string.")

    resumes = [candidate["resume"] for candidate in candidates]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english"
    )

    try:
        vectors = vectorizer.fit_transform(
            [job_description] + resumes
        )

        similarities = cosine_similarity(
            vectors[0:1],
            vectors[1:]
        ).flatten()

    except ValueError:
        similarities = [0.0] * len(candidates)

    ranked_candidates = []

    for index, candidate in enumerate(candidates):
        mandatory = calculate_mandatory_skill_coverage(
            candidate["resume"],
            mandatory_skills
        )

        preferred = calculate_preferred_skill_coverage(
            candidate["resume"],
            preferred_skills
        )

        similarity = round(float(similarities[index]), 4)

        experience = calculate_experience_alignment(
            candidate.get("candidate_experience_years"),
            candidate.get("min_experience_years"),
            config["default_experience_alignment"]
        )

        scoring = calculate_hybrid_score(
            mandatory["coverage"],
            preferred["coverage"],
            similarity,
            experience,
            config
        )

        ranked_candidates.append({
            "pair_id": candidate["pair_id"],
            **scoring,
            "mandatory_skill_coverage": mandatory,
            "preferred_skill_coverage": preferred,
            "text_similarity": similarity,
            "experience_alignment": experience
        })

    ranked_candidates.sort(
        key=lambda item: (
            -item["final_score"],
            item["pair_id"].casefold()
        )
    )

    for position, candidate in enumerate(ranked_candidates, start=1):
        candidate["rank"] = position

    return ranked_candidates