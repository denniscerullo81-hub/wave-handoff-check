---
name: wave-integrity
description: Check PCM payload completeness and bind inspection to file bytes.
---
# Wave payload integrity (WAVEINTEGRITYCHECK)
Calculate the expected PCM bytes as declared frame count times channel count times sample width; read the actual frames and compare. A shorter payload or incomplete final frame means HOLD. Save the SHA-256 of the entire inspected file with the report; a filename alone cannot identify exact bytes. This does not validate musical content or authenticity.
