## Text shared by the 48,000 SFT rows and the eval rows of fresh seeds 11, 12 and 13

A run is 13 words in a row, lowercased, as `overlap_check.py` counts them. The item's own lines are
its numbered past attempts and its new order; the rest of a prompt is its tier's template. A row with no
attempts shown has fewer than 13 words of its own, so it shares no run of them. The last column
takes each row that shows attempts and the one SFT prompt holding the most of its attempt lines, numbers
left out, then gives the mean and the largest of that count over the rows.

| eval seed | rows | copy of an SFT prompt | rows sharing a run, whole prompt | runs found in SFT prompts, whole prompt | rows sharing a run, item's own lines | runs found in SFT prompts, item's own lines | attempt lines one SFT prompt shares, mean / largest |
|---|---|---|---|---|---|---|---|
| 11 | 7200 | 0 | 7200 | 0.752 | 4800 | 0.334 | 1.68 / 3 of 16 |
| 12 | 7200 | 0 | 7200 | 0.751 | 4800 | 0.333 | 1.68 / 3 of 16 |
| 13 | 7200 | 0 | 7200 | 0.751 | 4800 | 0.333 | 1.70 / 3 of 16 |
