# Predicting high comment volume on Israeli political Facebook pages

HIT Applied Research Seminar · 29 December 2026 · v45

Question: does Hebrew word length, segment length and word rarity improve ranking over length, timing and page controls? The chronological test covers 2,255 later posts on 19 familiar pages. The primary comparison is B minus A in average precision (AP).

## Audit the reported results
Run `python audit.py` from a clean clone (Python 3.12, standard library). It writes the main table to stdout, recomputes precision, recall, F1 and accuracy from confusion counts and verifies the paired AP changes. AP and percentile intervals are archived inputs from the original run, not estimates from confusion counts. Aggregate tables and the two original plots are under results/. Use `python audit.py > main.csv` to save the table.

## Recover local files (optional, for the author)

Run START_HERE.py in PyCharm for the audit and a local filename search. It reads names in Downloads, Desktop, PycharmProjects and selected ZIP directories. No files are uploaded, extracted or executed by the search. Paths can contain private details. Do not post this output publicly. For the audit alone use audit.py.

## Independent reanalysis

The original post-level sample and manual decision mapping are missing. The cleaner was reconstructed from Appendix D.1. Historical equivalence is unverified. No new estimates replace the archived table. A clean checkout currently verifies aggregate arithmetic only.

Install with Python 3.12 in an isolated environment using `python -m pip install -r requirements.txt`. Run `python test_pipeline.py` for a synthetic test with smaller forests and ten resamples. It does not access the network. Run commands from the project root.

1. Run `python fetch.py` or put the matching archive in data/posts.zip. Its SHA-256 must match. The live download and real-data training have not been tested here.
2. If the original sample is recovered, place eligible_ids_min50.csv (Post_ID, PageName, dt, split) in data/ and run `python train.py`. Verify the original cleaner, labels, outputs and per-post scores before claiming replication.
3. Without the original IDs, run `python rebuild.py` to list columns. Run `python rebuild.py --date COLUMN` with the actual full publication timestamp column, adding --dayfirst if needed. Check the time window against 11,882 source rows. This exploratory variant retains the earliest cleaned exact copy globally. It omits manual near-copy decisions and media exceptions. Sample sizes and results may differ. Run `python train.py --exploratory` only for this separate analysis. Scores are stored privately in data/exploratory_scores.csv. Do not use this rerun to tune the reported study.

A and B use logistic regression. D and E use random forests. C and F add TF-IDF to A and B. Only B, E and F explicitly include complexity. Tune on validation AP and choose the lowest validation cutoff maximizing F1. The training label uses a strict page-specific 75th percentile. The original intervals used 2,000 paired page resamples (seed 42). Secondary comparisons are exploratory. AlephBERT was validation-only.

## Data and privacy
Schler et al. (2020), Profiling Astroturfing Facebook Users During Three Contiguous Israeli Election Periods, IEEE Big Data, doi:10.1109/BigData50022.2020.9378207. https://github.com/jschler/ILElectionData
No raw posts, comments, account credentials or individual review records are included. Keep data/ private.

## AI use
OpenAI ChatGPT assisted with literature, review forms, code, figures and writing. The student reviewed examples and ran the Hebrew encoder locally. The original scores were checked through refitting and comparisons to saved predictions. This reconstructed package only passed the aggregate audit. No generative model assigned high-comment labels. Full prompt and version history is unavailable.
