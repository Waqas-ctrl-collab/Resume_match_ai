
import json
from collections import defaultdict

from sklearn.metrics import ndcg_score

from src.matcher.ranking.baseline import rank_candidates_for_job


DEV_DATA_PATH = "data/dev_eval.jsonl"

RELEVANCE_THRESHOLD = 2
TOP_K = 5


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


def evaluate_groups(groups):
    ndcg_scores = []
    precision_scores = []

    print("\nBASELINE EVALUATION RESULTS")
    print("=" * 50)

    for job_description, candidates in groups.items():

        if len(candidates) < 2:
            continue

        mandatory_skills = candidates[0]["mandatory_skills"]

        # Ensure all candidates in a group use the same requirements.
        if any(
            candidate["mandatory_skills"] != mandatory_skills
            for candidate in candidates
        ):
            raise ValueError(
                f"Inconsistent mandatory skills: {job_description}"
            )

        ranked = rank_candidates_for_job(
            job_description,
            mandatory_skills,
            candidates
        )

        true_relevance = [
            candidate["relevance_score"]
            for candidate in ranked
        ]

        predicted_scores = [
            candidate["score"]
            for candidate in ranked
        ]

        ndcg = ndcg_score(
            [true_relevance],
            [predicted_scores],
            k=10
        )

        top_candidates = ranked[:TOP_K]

        relevant_count = sum(
            candidate["relevance_score"] >= RELEVANCE_THRESHOLD
            for candidate in top_candidates
        )

        precision = relevant_count / len(top_candidates)

        ndcg_scores.append(ndcg)
        precision_scores.append(precision)

        print("\nJob:", job_description)
        print("Candidates:", len(candidates))
        print("NDCG@10:", round(ndcg, 4))
        print("Precision@5:", round(precision, 4))

    if not ndcg_scores:
        raise ValueError("No ranking groups available.")

    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)

    print("Total Dev records:", sum(len(g) for g in groups.values()))
    print("Ranking groups:", len(ndcg_scores))
    print("Average NDCG@10:", round(sum(ndcg_scores) / len(ndcg_scores), 4))
    print("Average Precision@5:", round(sum(precision_scores) / len(precision_scores), 4))


def main():
    records = load_dev_data()
    groups = group_candidates(records)

    evaluate_groups(groups)


if __name__ == "__main__":
    main()
