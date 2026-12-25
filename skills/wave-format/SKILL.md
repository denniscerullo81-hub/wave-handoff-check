---
name: wave-format
description: Check PCM WAVE delivery contract for channel count, sample rate, and sample width.
---
# Wave format contract (WAVEFORMATCHECK)
Check the decoded file against the agreed delivery contract, not the filename or extension. Compare sample rate, channel count and sample width in bytes. This demo accepts ordinary uncompressed signed 16-bit PCM WAVE only. Flag a mismatch; do not silently resample or change channels. Unsupported formats are outside scope. A matching header does not prove a good mix.
