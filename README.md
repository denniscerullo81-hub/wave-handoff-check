# Wave Handoff Check

**Knolo Open-Source Challenge | Lane 3 | Apache License 2.0**

Two files can have the same name and still differ in what matters for delivery. This local tool checks the promised 16-bit PCM WAVE delivery profile, payload length, duration and coarse amplitude markers. It produces HOLD findings with references to four original Knowledge Pack rule cards. It never writes to the inspected file. It uses no audio from real people, no real music, no cloud services, no model calls, no credentials. Fixtures are synthetic constant sample values for testing only.

## Run the check

Python 3.12 and Node 24 were used locally. Python checker uses the standard library only. To inspect an ordinary PCM WAVE file:

```sh
python -B wavecheck.py example.wav --rate 48000 --channels 2 --min-seconds 0.1 --max-seconds 2
```

The default duration contract is intentionally tiny for the synthetic demo; set your own bounds when inspecting a real file. A `CONTRACT_CHECKS_PASS` result does not mean good sound, correct lyrics, music rights clearance, or actual audible clipping absence. `FULL_SCALE_HITS` identifies exact integer endpoints, not audible distortion. The tool reads the input into memory and is intended for bounded files. It does not evaluate compressed files or analyze LUFS, intersample peaks, mastering quality, or arbitrary RIFF metadata consistency. Do not treat it as a mastering certificate.

## Reproduce the evidence

```sh
npm ci --ignore-scripts --no-audit --no-fund
python -B -m unittest -v
bash build.sh
python -B replay.py
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify evidence/format.receipt.json --pack evidence/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite evidence/format.receipt.json --pack evidence/skills.v5
```

Dependency download is needed only for initial `npm ci`; the remaining checks are local and do not require a Knolo account, remote registry or model. The replay mounts the pinned skill image with the policy, searches each distinct mnemonic over MCP stdio, checks that the retrieved object matches its original source card, exports caller-redacted receipts, verifies and cites each with the installed Knolo CLI, and rejects a deliberately altered image. Separate deterministic software tests check the checker. The proof does not independently establish a real-world claim: rule retrieval and raw file checks are different kinds of evidence.

The `evidence/` folder contains four portable receipt bundles, the actual replay report with five synthetic scenarios and full CLI verify/cite outputs, the pinned `skills.v5` and its `policy.json`/`pins.json`. Rebuild in a new temporary home produced the same image bytes. All 10 unit tests passed; the replay succeeded twice. No private memory or transcripts were included in the box.

- SHA-256: `8a25752f18566ead2c14ceee48ffc3df10a5215080d37af57c7562bc0222591b`
- State root: `sha256-c4f887a22d1f5c542ae86406f5a707e8c088fbc5397638b89da37cd1101cf88c`

## Dependencies and provenance

Original rules, checker, tests and orchestration were authored and tested by an OpenAI AI assistant on behalf of the human entrant, who has authorized release under Apache-2.0. No independent human engineering review is claimed. See LICENSE for licensing terms. Official Knolo docs were used to understand MCP, local pack mounting and portable receipts. Third-party dependencies are not redistributed in this archive; their licenses remain unchanged: Knolo and MCP packages, OpenTelemetry API and TypeScript use Apache-2.0; Zod uses MIT. See the pinned `package-lock.json`. Official reference: https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md and https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md.
