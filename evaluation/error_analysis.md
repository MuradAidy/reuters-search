# Error Analysis

## Q9 — Oil Production, May 1987, Saudi Arabia

The hybrid system achieved a Precision@10 of 0.60 and an nDCG@10 of 0.5552. Some retrieved articles discussed vegetable oil rather than petroleum production. Other results concerned countries outside Saudi Arabia or different publication dates. This suggests limitations in semantic disambiguation and the balance between textual, temporal, and geographic signals.

## Q12 — Bank Profits, Canada

Although Precision@10 reached 1.00, only two of the top ten articles were judged fully relevant. Several results discussed banks in other countries. The hybrid system achieved a lower MAP than BM25, suggesting that geographic scoring did not sufficiently improve the ranking of Canadian banking articles.

## Q15 — 20 October 1987, New York

The hybrid system achieved a Precision@10 of 0.70 and an nDCG@10 of 0.6253. Several retrieved articles matched the requested date but concerned Japan or other locations. Without textual keywords, the system relied entirely on temporal and geographic scoring. The results suggest that geographic approximation or insufficient geographic discrimination may have affected ranking quality.

## Conclusion

The hybrid system improved overall retrieval performance compared with BM25. However, geographic ambiguity, semantic ambiguity, and the balance between ranking signals remain limitations. These findings are based on the proposed relevance judgments and require human validation before final reporting.