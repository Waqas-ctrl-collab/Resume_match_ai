# Golden Evaluation Dataset Specification

## 1. Project Overview

This document defines a frozen Golden Evaluation Dataset for measuring the relevance and ranking quality of the Resume-to-Job Matching Assistant.

The dataset provides a consistent benchmark for comparing keyword search and hybrid ranking approaches.

## 2. Four-Tier Relevance Labeling Rubric

| Score | Label | Meaning |
|---|---|---|
| 3 | Ideal Match | Meets all core technical requirements |
| 2 | Strong Match | Meets most requirements with minor skill gaps |
| 1 | Adjacent Match | Has transferable skills but misses key requirements |
| 0 | Hard Negative | Does not meet essential technical requirements |

### 2.1 Labeling Boundary Rules

- Score 3: Candidate meets all essential skills and demonstrates relevant practical project experience.
- Score 2: Candidate meets primary technical requirements but may miss one secondary skill.
- Score 1: Candidate has transferable skills but lacks important role-specific experience.
- Score 0: Candidate lacks the essential technical stack, even if the job title looks similar.

### 2.2 Reviewer Consistency

- Reviewers must evaluate skills and evidence, not job titles alone.
- Missing information must not be treated as confirmed experience.
- Each score must include a short explanation.
- Two reviewers should achieve at least 85% agreement.

## 3. Dataset Composition

The Golden Evaluation Dataset contains 120 synthetic resume-job description pairs.

### 3.1 Role Families

| Role Family | Number of Pairs |
|---|---:|
| AI/ML | 30 |
| Backend | 30 |
| Frontend | 30 |
| Data | 30 |
| **Total** | **120** |

### 3.2 Hard Negatives

30 pairs (25%) are hard negatives.

Hard negatives contain similar job titles but incorrect core technical skills.

Examples:
- Python Backend Developer vs. Java Spring Boot Developer.
- React Developer vs. Angular Developer.
- Machine Learning Engineer vs. Java Backend Engineer.
- Data Analyst vs. Frontend Developer.

### 3.3 Fresh Graduate Representation

The dataset includes both fresh graduates and experienced candidates.

Fresh graduate resumes contain limited professional experience and emphasize academic projects, internships, and technical skills.

## 4. Evaluation Slices

The dataset will be evaluated across the following categories:

| Slice | Categories |
|---|---|
| Experience Level | Fresh Graduate, Experienced |
| Resume Length | Short, Long |
| Role Family | AI/ML, Backend, Frontend, Data |
| Relevance Score | 0, 1, 2, 3 |

Additional benchmark fields:
- `candidate_experience_years`
- `min_experience_years`
- `experience_slice`
- `mandatory_skills`

Synthetic experience assumptions:
- Fresh graduates are assigned 0 years of experience.
- Experienced candidates are assigned 3 years.
- Junior/intern roles are assigned 0 minimum required years.
- Other roles are assigned 2 minimum required years.
- Experience slices are `fresh_grad_0_1yr` and `experienced_2plus`.

These assumptions are synthetic benchmark rules, not real candidate employment records.

## 5. Dataset Versioning

- Dataset version: `v1.0`.
- The final evaluation dataset is frozen before model experiments.
- A SHA-256 checksum verifies dataset integrity.
- Any dataset modification requires a new version.
- The final holdout test set must not be used for hyperparameter tuning.

## 5.1 Frozen Dataset Integrity

- Dataset File: `data/golden_eval_v1.json`
- Dataset Version: v1.0
- Total Pairs: 120
- Hard Negatives: 30 (25%)
- Score Distribution:

| Relevance Score | Number of Pairs |
|---|---:|
| 0 – Hard Negative | 30 |
| 1 – Adjacent Match | 35 |
| 2 – Strong Match | 12 |
| 3 – Ideal Match | 43 |
| **Total** | **120** |

- SHA-256:

`153FDA62957A5DE9184676FB6746748632E5C77D477C5D07676E346499B2E01B`

- Frozen Date: 2026-12-30

The dataset is frozen for evaluation. Any future changes must create a new dataset version. The final holdout must not be used for hyperparameter tuning.