import json
from collections import defaultdict

from src.matcher.ranking.baseline import rank_candidates_for_job as baseline_rank
from src.matcher.ranking.hybrid_matcher import rank_candidates_for_job as hybrid_rank


DEV_DATA_PATH = "data/dev_eval.jsonl"

def load_dev_data():
    records = []

    with open(DEV_DATA_PATH, "r", encoding="utf-8") as file:
        for line in file:
            records.append(json.loads(line))

    return records

def group_candidates(records):
    groups = defaultdict(list)

    for record in records:
        groups[record["job_description"]].append(record)

    return groups

def prepare_hybrid_candidates(candidates):
    return [
        {
            "pair_id": candidate["pair_id"],
            "resume": candidate["resume"],
            "candidate_experience_years": candidate.get(
                "candidate_experience_years"
            ),
            "min_experience_years": candidate.get(
                "min_experience_years"
            )
        }
        for candidate in candidates
    ]


def compare_group_rankings(job_description, candidates):
    mandatory_skills = candidates[0]["mandatory_skills"]

    baseline_results = baseline_rank(
        job_description,
        mandatory_skills,
        candidates
    )

    hybrid_candidates = prepare_hybrid_candidates(candidates)

    hybrid_results = hybrid_rank(
        job_description=job_description,
        mandatory_skills=mandatory_skills,
        candidates=hybrid_candidates
    )

    return baseline_results, hybrid_results

def print_group_comparison(job_description, candidates):
    baseline_results, hybrid_results = compare_group_rankings(
        job_description,
        candidates
    )

    baseline_order = [
        candidate["pair_id"]
        for candidate in baseline_results
    ]

    hybrid_order = [
        candidate["pair_id"]
        for candidate in hybrid_results
    ]

    if baseline_order == hybrid_order:
        return False

    print("\nJob:", job_description)
    print("Baseline ranking:", baseline_order)
    print("Hybrid ranking:", hybrid_order)

    return True


def main():
    records = load_dev_data()
    groups = group_candidates(records)

    changed_groups = 0
    evaluated_groups = 0

    for job_description, candidates in groups.items():

        if len(candidates) < 2:
            continue

        evaluated_groups += 1

        changed = print_group_comparison(
            job_description,
            candidates
        )

        if changed:
            changed_groups += 1

    print("\n" + "=" * 50)
    print("RANKING COMPARISON SUMMARY")
    print("=" * 50)
    print("Evaluated groups:", evaluated_groups)
    print("Changed rankings:", changed_groups)
    print("Unchanged rankings:", evaluated_groups - changed_groups)


if __name__ == "__main__":
    main()