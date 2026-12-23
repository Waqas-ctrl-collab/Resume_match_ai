# AI Resume Matcher
AI-powered resume matching and candidate ranking system

# AI Resume Matcher

An AI-powered Resume Matcher project that aims to match candidate profiles with relevant job postings based on their skills and experience.

## Project Overview

This project starts with a reproducible synthetic dataset containing:

- 300 candidate profiles
- 60 job postings
- 1,200 application outcomes

The dataset includes realistic variations in skill names, casing, and candidate experience.

## Technologies Used

- Python 3.12
- Scikit-learn
- FastAPI
- Pydantic
- Pytest

## Project Structure

resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       ├── data_gen.py
│       ├── taxonomy/
│       │   └── __init__.py
│       ├── ranking/
│       │   └── __init__.py
│       ├── safety/
│       │   └── __init__.py
│       └── api/
│           └── __init__.py
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md


## Installation

Clone the repository:

```bash
git clone https://github.com/Waqas-ctrl-collab/Resume_match_ai.git
cd resume-matcher-ai
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Generate Dataset

Run:

```bash
python -m src.matcher.data_gen
```

Generated CSV files will be saved in `data/synthetic/`.

## Run Tests

```bash
python -m pytest tests/ -v
```

The reproducibility test verifies that the generated CSV files are byte-identical when using the same random seed.

## Project Status

Week 1 – Repository setup and synthetic dataset generation completed.