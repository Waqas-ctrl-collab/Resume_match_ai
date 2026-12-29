import json
import shutil
import re
from pathlib import Path

DATA_FILE = Path("data/golden_eval_v1.json")
BACKUP_FILE = Path("data/golden_eval_v1.json.bak")


def extract_mandatory_skills(job_description):
    match = re.search(r"requiring\s+(.+?)[.]", job_description, re.IGNORECASE)

    if not match:
        return []

    skills_text = match.group(1)

    skills = re.split(r",\s*|\s+and\s+", skills_text)

    return [skill.strip() for skill in skills if skill.strip()]


def main():
    if not BACKUP_FILE.exists():
        shutil.copy2(DATA_FILE, BACKUP_FILE)

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for record in data:
        record["mandatory_skills"] = extract_mandatory_skills(
            record["job_description"]
        )

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print("Mandatory skills added successfully.")
    print(f"Total records: {len(data)}")


if __name__ == "__main__":
    main()