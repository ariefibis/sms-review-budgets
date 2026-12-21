# What a spam score misses
Measuring template coverage under fixed SMS review budgets

Mohammed Arief · 22 December 2026 · v1.0 · Exploratory preprint · No peer review or independent human validation.

OpenAI ChatGPT designed the experiment, wrote and ran the code, drafted the manuscript and prepared the figure at the named researcher's request. This repository documents an AI-generated analysis of public data. No claim of plagiarism certification or human-only authorship is made.

Across five held-out queues, reviewing 50 messages per queue in character-model score order surfaced 123 distinct spam text groups. Deferring similar messages at cosine 0.75 surfaced 228. At 100 reviews per queue this policy also surfaced 54 legitimate messages versus zero in score order. Groups are lexical proxies for templates. The queues are simulated. No live blocking was tested.

## Reproduce
Use Python 3.12.16 in a clean virtual environment. From this directory run

    python -m pip install -r requirements.txt
    python study.py
    python check.py

The script downloads the [public TSV mirror](https://github.com/justmarkham/pycon-2016-tutorial/blob/master/data/sms.tsv) or accepts a local copy with python study.py /path/to/sms.tsv. The file digest must match. Source dataset [Almeida and Hidalgo, UCI SMS Spam Collection](https://doi.org/10.24432/C5CC84). Treat message contents as potentially sensitive. Do not open embedded links. Raw messages are excluded.

Running the script replaces results.csv. Five folds × two models × six policies × 100 nested depths give 6,000 rows. The fields test, spam and groups count held-out messages, positives and positive components. AP is the original ranking's average precision. found, ham, unique and strict count positive components at 0.65, legitimate reviews, distinct spam strings and positive components at 0.85 respectively. See the PDF for details. To rebuild it install reportlab and DejaVu fonts at the Linux paths in paper.py and run python paper.py.

## Limitations
These are historical data. Neither threshold selection nor evaluation was preregistered. Lexical group definitions can favour lexical diversity. Full batches are assumed available. No operational campaign labels or reviewer measurements are available. See AUTHOR-REVIEW.md for a proposed extension.
