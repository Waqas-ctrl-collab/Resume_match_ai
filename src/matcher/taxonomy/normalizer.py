from pathlib import Path
import re
import json



PROJECT_ROOT = Path(__file__).resolve().parents[3]

TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"

with TAXONOMY_PATH.open("r", encoding="utf-8") as file:
    taxonomy = json.load(file)


context_keywords = {
    "programming",
    "developer",
    "language",
    "coding",
    "software",
    "experience"
}

def extract_skills(text: str) -> dict:

    canonical_skills = set()
    matched_aliases = set()


    for canonical, method_aliases in taxonomy.items():
        for alias in method_aliases:
            result = []
            if len(alias) == 1 or alias.lower() == "go":
                pattern = rf"(?<![A-Za-z0-9_.+#&]){re.escape(alias)}(?![A-Za-z0-9_.+#&])"

                matches = re.finditer(pattern, text, flags= re.IGNORECASE)

                for match in matches:
                    start = match.start()
                    end = match.end()

                    after_text = text[end:]
                    after_words = after_text.split()
                    next_words = after_words[:2]

                    before_text = text[:start]
                    before_words = before_text.split()
                    previous_words = before_words[-2:]

                    nearby_words = previous_words + next_words



                    has_context = any(
                        keyword in word.lower()
                        for word in nearby_words
                        for keyword in context_keywords
                        )
                                
                    if has_context:
                        result.append(match.group())
                        

            else:
                pattern = rf"(?<![A-Za-z0-9_.+#]){re.escape(alias)}(?![A-Za-z0-9_.+#])"
                matches = re.finditer(pattern, text, flags=re.IGNORECASE)


                for match in matches:
                    result.append(match.group())

            if result:
                canonical_skills.add(canonical)

                for matched in result:
                    matched_aliases.add(matched)

    return {
    "canonical_skills": sorted(canonical_skills),
    "matched_aliases": sorted(matched_aliases)
}

test_cases = [
    "Python and React",
    "I know C++ and C#",
    "I use pytest for Python testing",
    "React.js and Node.js",
    "Google and Microsoft",
    "I have experience in R programming",
    "I have programming experience. I like R&B music.",
    "I know R, programming is interesting",
    "I use R language for data analysis",
    "I have experience in R",
    "I want to go to school",
    "I use Go language for backend development",
    "Go developer",
    "Google Sheets and good leadership",
    "PYTHON and REACT"
]

for text in test_cases:

    result = extract_skills(text)
    print("\nText:",text)
    print("Result:", result)


    