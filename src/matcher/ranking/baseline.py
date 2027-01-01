
from src.matcher.taxonomy.normalizer import extract_skills


def normalize_required_skills(required_skills: list[str]) -> set[str]:
    normalized = set()

    for skill in required_skills:
        result = extract_skills(
            f"I have experience with {skill} programming"
        )

        if result["canonical_skills"]:
            normalized.update(result["canonical_skills"])
        else:
            normalized.add(skill.lower().strip())

    return normalized


def calculate_skill_score(resume_text: str, required_skills: list[str]) -> dict:
    """
    Calculate the percentage of required job skills
    found in the candidate's resume.
    """

    if not required_skills:
        return {
            "matched_skills": [],
            "missing_skills": [],
            "score": 0.0
        }

    result = extract_skills(resume_text)
    candidate_skills = set(result["canonical_skills"])

    normalized_required = normalize_required_skills(required_skills)

    matched_skills = sorted(candidate_skills & normalized_required)
    missing_skills = sorted(normalized_required - candidate_skills)

    score = len(matched_skills) / len(normalized_required)

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "score": round(score, 4)
    }


def rank_jobs(resume_text: str, jobs: list[dict]) -> list[dict]:
    """
    Rank jobs by mandatory skill match percentage.
    """

    ranked_jobs = []

    for job in jobs:
        result = calculate_skill_score(
            resume_text,
            job.get("required_skills", [])
        )

        ranked_jobs.append({
            "job_id": job["job_id"],
            "title": job["title"],
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "score": result["score"]
        })

    ranked_jobs.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_jobs



def rank_candidates_for_job(job_description: str, mandatory_skills: list[str], candidates: list[dict]) -> list[dict]:
    """
    Rank multiple candidates for one job using mandatory skill match.
    """

    ranked_candidates = []

    for candidate in candidates:
        result = calculate_skill_score(
            candidate["resume"],
            mandatory_skills
        )

        ranked_candidates.append({
            "pair_id": candidate["pair_id"],
            "relevance_score": candidate["relevance_score"],
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "score": result["score"]
        })

    ranked_candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return ranked_candidates
