---
name: wave-amplitude
description: Flag excessive full-scale samples or unexpectedly silent 16-bit PCM delivery.
---
# Wave amplitude check (WAVEAMPLITUDECHECK)
For signed 16-bit PCM, count exact endpoint samples 32767 and -32768 and count nonzero samples across channels. Any full-scale hits or complete digital silence deserve review under the example contract; distinguish full-scale hits from proven audible clipping. Do not normalize on behalf of the sender. Quiet audio, intentional silence, intersample peaks, LUFS and subjective sound quality need different checks.
