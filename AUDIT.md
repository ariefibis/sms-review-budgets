# Does the queue find more patterns or just find them earlier?

**Automated research supplement v1.1 | 22 December 2026 | Not peer reviewed**

Companion to [What a spam score misses, v1.0](https://github.com/ariefibis/sms-review-budgets/releases/tag/v1.0). OpenAI ChatGPT chose the comparisons, implemented and ran the analysis and wrote this supplement at Mohammed Arief's request. No human assessments, external replication or independent validation are claimed.

## Finding

In a simulated review of SMS spam, restricting the shortlist to the top 100 messages preserved the early benefit of deferring similar texts. At 50 reviews per queue, the restricted and unrestricted batch methods each averaged 228.4 distinct spam groups against 127.6 in score order. The restricted method gained 105, 98, 100, 101 and 100 groups respectively over score order. It also beat random selection within the shortlist in expectation for every split. All five splits reuse the same corpus.

At 75 reviews the shortlist mattered. Compared with unrestricted deferral, the cap gave up 75.4 groups on average while exposing 2.8 fewer legitimate messages. At 100 reviews the capped method had exhausted the shortlist. Its equality with score order at that depth is guaranteed by construction. Reordering brings variety forward. Reaching more groups at the end requires changing the pool.

## Results across splits

Each cell shows mean distinct spam groups / mean legitimate messages selected. Depth is per queue. Each split contains five queues. Values are totals over those queues averaged over five splits. Fractional values reflect averages or exact expectations.

| Review policy | 50 reviews | 75 reviews | 100 reviews |
|---|---:|---:|---:|
| Score order | 127.6 / 0 | 194.8 / 0 | 269.4 / 0.4 |
| Random from top 100 | 171.0 / 0.2 | 225.6 / 0.3 | 269.4 / 0.4 |
| Capped at 100 | 228.4 / 0 | 268.8 / 0.2 | 269.4 / 0.4 |
| Full batch | 228.4 / 0 | 344.2 / 3.0 | 415.2 / 54.0 |
| Training vocabulary | 234.2 / 0 | 350.8 / 3.6 | 418.2 / 59.2 |

At depth 50 the training vocabulary gave the most groups on average. At depth 100 it also brought the most legitimate messages into review. Inspection is distinct from blocking. Zero observed legitimate reviews in a cell does not establish zero operational risk.

## Reproduction and methods

The unmodified v1.0 study and checks reproduced all 6,000 rows byte for byte on Python 3.12.16 with the pinned dependencies. A second implementation used token sets and union-find for grouping and incremental sparse comparisons for deferral. At seed 42 it matched all four count fields for score order and batch cosine 0.75 across five folds at depths 50, 75 and 100. It shares the original modelling libraries. The same AI system conducted both runs.

The source is the 5,574-row [TSV mirror](https://github.com/justmarkham/pycon-2016-tutorial/blob/master/data/sms.tsv) of [Almeida and Hidalgo's SMS Spam Collection](https://doi.org/10.24432/C5CC84). The grouping unit is a connected component at digit-masked token Jaccard similarity of at least 0.65. The stricter 0.85 endpoint and literal string counts are in the CSV. At depth 50, the stricter metric yielded 247.2 groups under the cap versus 152.6 in score order.

Keep the v1.0 character TF-IDF logistic classifier fixed in design and refit on each training fold. Use five stratified group folds per seed, 42 through 46. For batch deferral, fit character TF-IDF on the unlabelled test fold. Accept the next candidate unless cosine similarity to any previously accepted text reaches 0.75. Fill any shortage with deferred messages in original order. The capped version restricts selection to the first 100 ranks but still fits the vocabulary on the full batch. The training variant uses the classifier's training vocabulary and all candidates.

For uniform sampling without replacement from the first 100 ranks, a group with n messages appears with probability 1 minus C(100-n,k) divided by C(100,k), where C is the binomial coefficient. Sum this over spam groups for expected coverage. Expected legitimate reviews equal k times the legitimate fraction of the shortlist.

## Limits and next test

These are exploratory comparisons selected after seeing v1.0. Repeated splits measure sensitivity to partitioning. They cannot establish generalisation to new data. Similar words may call for different security actions. The experiment measured lexical groups, with no human decisions, time measurements or campaign identities. The original 30-pair exercise remains unscored. A useful next study would have practitioners define distinct actions, judge cases without seeing predictions and test their criteria on a separate sample. Preserve uncertain decisions and disagreements.

## Reproduce from the repository root

Use the v1.0 requirements and the exact TSV snapshot. Run python study.py /path/to/sms.tsv, then python check.py, then python audit.py /path/to/sms.tsv. The last command writes sensitivity.csv. Compare it with the committed [results](sensitivity.csv). The [audit script](audit.py) verifies input and baseline digests. Disable Git line-ending conversion for results.csv if checking byte identity. Run with assertions enabled. No raw messages are included.
