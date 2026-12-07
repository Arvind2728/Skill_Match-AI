# SkillMatch — Final-year project guide

## Abstract
SkillMatch is a local-first web application designed to help students compare their technical resume content with a target job description. It uses a dictionary-based skill extraction algorithm and term frequency–inverse document frequency vectors with cosine similarity. The interface presents an interpretable match index, missing skills and suggestions. SQLite stores derived reports, allowing users to review prior analyses without retaining the original documents.

## Problem statement
Students often find it difficult to map their technical skills to the language in job postings. A transparent tool can surface possible gaps, while keeping final decisions about qualifications with the student.

## Objectives
- Build an end-to-end web application and JSON API.
- Implement lexical NLP without external services.
- Provide interpretable skill matching and category-level visualizations.
- Persist and export reports, with user-controlled saving and deletion.
- Evaluate correctness using automated tests and labeled examples.

## Modules
1. Frontend: text entry, sample data, report visualizations, history, JSON export.
2. Analysis engine: normalization, bounded aliases, TF-IDF, cosine and weighted score.
3. Backend: validation, HTTP routing, local-origin restriction.
4. Database: report records (`id`, `title`, `created`, `result` JSON).

## Suggested evaluation (not yet performed)
Collect 30–50 consented, de-identified or fictional resume/job pairs. Manually annotate skills with a second reviewer when possible. Split development examples from evaluation examples. Compute skill extraction precision, recall and F1. Compare skill-only, TF-IDF-only and combined results against human relevance ratings, report Spearman correlation and discuss disagreements. Measure response time on different input lengths. Do not invent accuracy numbers or claim hiring outcomes.

## Viva questions
- Why use TF-IDF rather than raw word counts? How does IDF behave with two documents?
- Why is cosine similarity independent of overall vector magnitude?
- What are false positives in dictionary-based skill detection?
- How are Java and JavaScript separated?
- Why are the score weights configurable design choices rather than model training?
- How does SQLite store derived reports? Why are parameterized queries useful?
- Why is the local HTTP server not suitable for production deployment?
- How could semantic embeddings, contextual extraction and a larger evaluation corpus improve the approach?

## Suggested development milestones
1. Extend the skill dictionary and add regression tests.
2. Add one substantial original feature, e.g. ranking multiple job descriptions or extracting PDF text with a reviewed library.
3. Collect evaluation data and record actual metrics.
4. Add your own screenshots, implementation notes and contribution history.
5. Prepare your demonstration and cite external resources used.
