# Published results on DEAM static emotion, for context

Report §4.3 (Task 1, findings and model results). Numbers were read from the papers themselves; R² is the common
metric because it does not depend on how the 1–9 ratings are rescaled. The protocols differ, so the table places our
results among published ones without ranking them.

| Study | Data and protocol | Model and features | Valence R² | Arousal R² |
|---|---|---|---:|---:|
| **This project** (test set, `notebooks/VisualToSoundtrack_DEAM.ipynb` B.4) | DEAM, 1,744 45-s clips (2013–2014 sets), static ratings; split by artist group: 1,424 development / 320 test, choices made by grouped CV on the development set only | eGeMAPS (88) + MERT-v1-95M layer 7 (768); Ridge for valence, SVR for arousal | **0.528** | **0.622** |
| Yang (2023), Table 5 | DEAM, 1,744 songs, static labels scaled to [0, 1]; random 8:2 train/test split | muSi-ABC: 2-D CNN + BiLSTM + attention on frame-level eGeMAPS | 0.5581 | 0.6233 |
| Kang & Herremans (arXiv v3), Tables II–III | DEAM, 1,802 items, static labels on 1–9; random 70/15/15 split (1,261 / 271 / 270) | MERT-v1-95M (layers 5 and 6 concatenated) + chord and key features, trained on DEAM alone; MERT alone: 0.4972 / 0.5951 | 0.5131 | 0.6025 |
| Weninger, Eyben & Schuller (2013), Table 2a | MediaEval 2013 "Emotion in Music" static task (the precursor of DEAM's 2013 set), official test set; 700 development songs | SVR on the ComParE acoustic feature set (openSMILE); a BLSTM averaged over segments reached valence 0.477 | 0.421 | 0.646 |

## What the comparison shows

- Our test scores fall in the range of recent published results on DEAM's static labels: valence 0.528 between
  0.513 and 0.558, arousal 0.622 against 0.603 and 0.623.
- Arousal is predicted better than valence in every study, as in our A.5–B.4 findings; valence is the harder target.
- Our split is stricter than the random splits of the two recent papers: no identified artist group appears in both
  the development and the test set (groups are formed from the artist credits, notebook A.4 and B.1), so the test score
  is measured on artists the models did not train on, with one known exception: artist credits cannot reveal band
  membership, and 3 of the 320 test clips (0.9%) come from a band whose members also appear in the development set.
  A random split can put clips of the same artist on both sides.
- Differences that rule out a ranking: data (1,744 clips vs 1,802 items including the 58 full-length 2015 songs; the
  2013 task used a different, earlier collection), split (artist-grouped vs random vs official), models and features
  (deep sequence models vs our two regressors on time-averaged features).

Suggested wording for the report: "On the test set of held-out artist groups (disjoint by artist credits) the eGeMAPS + MERT models reach R² 0.528 for
valence and 0.622 for arousal. For context, Yang (2023) reports 0.558 and 0.623 with a CNN–BiLSTM–attention model on
eGeMAPS features, and Kang and Herremans report 0.513 and 0.603 with MERT and chord features, both on random splits of
DEAM; in the MediaEval 2013 static task, an SVR on the ComParE features reached 0.421 and 0.646 on the official test set. Our results are in the same range, obtained with a
stricter split; the protocols differ too much for a ranking."

## References

- J. Yang, "Musi-ABC for Predicting Musical Emotions," *IEEE Access*, vol. 11, 2023. DOI 10.1109/ACCESS.2023.3300042.
  <https://ieeexplore.ieee.org/document/10197391> (Section IV-A; Table 5).
- J. Kang and D. Herremans, "Towards Unified Music Emotion Recognition across Dimensional and Categorical Models,"
  arXiv:2502.03979 (v3). <https://arxiv.org/abs/2502.03979> (Section III-A1, Section IV-A, Tables I–III).
- F. Weninger, F. Eyben and B. Schuller, "The TUM Approach to the MediaEval Music Emotion Task Using Generic Affective
  Audio Features," *MediaEval 2013 Workshop*, CEUR Workshop Proceedings vol. 1043.
  <https://ceur-ws.org/Vol-1043/mediaeval2013_submission_7.pdf> (Table 2a).
- A. Aljanaki, Y.-H. Yang and M. Soleymani, "Developing a benchmark for emotional analysis of music," *PLOS ONE*
  12(3): e0173392, 2017. DOI 10.1371/journal.pone.0173392. Dataset reference; it reports no static regression
  baseline comparable to ours (the static task ran only in 2013).
