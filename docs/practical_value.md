# Practical value: the problem in published studies, and what the system does about it

Report §4.1. The need is shown with published studies; the system's side is measured on the published images
(`eval/results/worked_example.md`).

## The problem

**Finding music takes time, and licensing is a barrier.** Berklee's survey *In Sync: Music and Video 2026* asked 1,003
people in the United States who make social media video with music (51.9% video creators, 36.5% musicians, the rest
marketers, music supervisors and people who do both equally):

| Finding | Share of respondents | Page |
|---|---|---|
| Spend 15 minutes or more finding music for a single video | 50.6% (30 minutes or more: 16.3%) | 26 |
| Meet at least one barrier when they want to use popular music | 86.6% | 24 |
| – cost | 42.9% | 24 |
| – understanding how to license music legally | 33.6% | 24 |
| – different rules on different platforms | 32.9% | 24 |
| – fear of a copyright strike or Content ID claim | 32.3% | 24 |
| – time to find and clear a track | 30.5% | 24 |

**Creators describe the music they want by its feeling.** In a formative study with video creators, Hammad et al. (2025)
found that they described music as "vibes" rather than in musical terms, which makes it hard to say what to search for.

## What the system does about it

| Need | In Visual-to-Soundtrack |
|---|---|
| Find music that fits a feeling | The image, the user's own words or a point on the emotion map sets the target; the 37 catalog tracks are ranked by predicted valence and arousal, and the user listens to the five nearest |
| Avoid cost | The catalog contains only openly licensed music (CC BY 4.0 and CC BY-NC 4.0) |
| Understand the licence | Tracks that do not fit the intended use are excluded by rule, and the conditions are explained with cited passages from Creative Commons documents |
| Credit correctly | The end credit and the credits file (title, author, source, licence, changes) are written automatically |

For the Munch sample and a 10-second video, the system's processing took about 11 s: 1.8 s to read the image, 5.5 s for
the recommendation with cited licence conditions, and 3.8 s for the video. This leaves out the time the user spends
listening and choosing.

## Limits of this evidence

- The survey covers social media video in the United States, and its barriers concern popular music. It shows that the
  problem exists for a neighbouring group; it did not ask people who set still images to music.
- Its search times are self-reported and may include listening, so they must not be set against the 11 s as a speed-up.
- In the same survey, most respondents choose music by what is trending, and 9.9% put mood before trends (page 13). The
  system is meant for work where the mood of the image comes first, such as photography, paintings and wallpapers.
- The system chooses from 37 tracks; music sites offer far more. A larger catalog is the direct improvement.

## References

- Berklee Emerging Artistic Technology Lab, *In Sync: Music and Video 2026 — Creators, Musicians, and the Age of AI*,
  2026. Conducted by Praxia Insights with support from Adobe; no weighting applied (pages 48–51).
  <https://www.berklee.edu/beatl/in-sync-music-and-video-2026>
- N. Hammad, C. A. Fraser, E. Harpstead, J. Hammer and M. Dontcheva, "'It's more of a vibe I'm going for': Designing
  Text-to-Music Generation Interfaces for Video Creators," *ACM Designing Interactive Systems Conference (DIS)*, 2025.
  DOI 10.1145/3715336.3735814. <https://research.adobe.com/publication/its-more-of-a-vibe-im-going-for-designing-text-to-music-generation-interfaces-for-video-creators/> (abstract)
