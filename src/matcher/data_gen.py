import random
import csv
from datetime import datetime, timedelta


def save_csv(filename, data):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)


def generate_dataset(seed=42):
    random.seed(seed)

    candidates = []

    cities = ["Karachi", "Lahore", "Islamabad", "Hyderabad"]

    skills = [
        "Python", "python ", "Java", "React",
        "Node.js", "NodeJS", "SQL", "Machine Learning"
    ]

    for i in range(300):
        candidate = {
            "candidate_id": i + 1,
            "city": random.choice(cities),
            "years_exp": random.randint(0, 10),
            "raw_skills": random.sample(skills, k=random.randint(1, 4)),
            "resume_text": f"Candidate {i + 1} has experience in technology."
        }

        candidates.append(candidate)

    jobs = []

    job_titles = [
        "Python Developer",
        "AI Engineer",
        "ML Engineer",
        "Data Analyst",
        "Backend Developer"
    ]

    for i in range(60):
        job = {
            "job_id": i + 1,
            "title": random.choice(job_titles),
            "required_skills": random.sample(skills, k=3),
            "preferred_skills": random.sample(skills, k=2),
            "created_at": (
                datetime(2026, 12, 23) -
                timedelta(days=random.randint(0, 180))
            ).isoformat()
        }

        jobs.append(job)


    applications = []

    all_pairs = [
        (candidate_id, job_id)
        for candidate_id in range(1, 301)
        for job_id in range(1, 61)
    ]

    selected_pairs = random.sample(all_pairs, 1200)

    base_date = datetime(2026, 12, 23)

    for candidate_id, job_id in selected_pairs:
        application = {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": (
                base_date - timedelta(days=random.randint(0, 180))
            ).isoformat(),
            "shortlisted": random.randint(0, 1)
        }

        applications.append(application)


    save_csv("data/synthetic/candidates.csv", candidates)
    save_csv("data/synthetic/jobs.csv", jobs)
    save_csv("data/synthetic/applications.csv", applications)

    return candidates, jobs, applications


if __name__ == "__main__":
    generate_dataset()
    print("Dataset generated successfully!")