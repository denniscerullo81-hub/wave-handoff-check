---
name: wave-duration
description: Compare declared PCM frame duration with delivery bounds.
---
# Wave duration contract (WAVEDURATIONCHECK)
Compute declared duration from frames divided by sample rate, and compare inclusive lower and upper delivery bounds. A duration inside bounds is not evidence that the file contains all expected content. The actual PCM length must also pass the integrity check. Do not stretch, trim or regenerate the file without approval.
