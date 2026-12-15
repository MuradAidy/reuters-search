
# Error Analysis

## Q9 — Oil Production, May 1987, Saudi Arabia

The hybrid system achieved a Precision@10 of 0.50,
an AP of 0.3218, and an nDCG@10 of 0.4858.

Some retrieved articles discussed vegetable oil
rather than petroleum production. Other results
concerned different countries or publication dates.

These results highlight limitations in semantic
disambiguation and the balance between textual,
temporal, and geographic signals.

## Q12 — Bank Profits, Canada

The hybrid system achieved a Precision@10 of 1.00,
an AP of 0.7143, and an nDCG@10 of 0.6574.

Although all top ten results were at least partially
relevant, several articles discussed banks outside
Canada.

Both BM25 and the hybrid system achieved the same
AP and nDCG@10 scores, suggesting that additional
ranking signals did not improve retrieval
performance for this query.

## Q15 — 20 October 1987, New York

The hybrid system achieved a Precision@10 of 0.60,
an AP of 0.4869, and an nDCG@10 of 0.6526.

Several retrieved articles matched the requested
date but concerned Japan or other locations.

Without textual keywords, the hybrid system relied
on temporal and geographic scoring for relevance.

Geographic approximation and insufficient geographic
discrimination may have affected ranking quality.

## Conclusion

The hybrid system improved overall retrieval
performance compared with BM25.

Relative improvements were approximately:

- Precision@10: 9.60%
- MAP: 14.81%
- nDCG@10: 26.93%

The hybrid system achieved the highest MAP (0.7157),
while BM25 with temporal and geographic scoring
achieved the highest nDCG@10 (0.7162).

Geographic ambiguity, semantic ambiguity, and the
balance between ranking signals remain limitations.

These findings are based on 429 manually reviewed
relevance judgments across 15 queries.
