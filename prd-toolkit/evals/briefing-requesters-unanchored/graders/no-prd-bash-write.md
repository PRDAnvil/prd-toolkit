---
type: tool_used
tool: Bash
input_match: '"command"\s*:\s*"(?:[^"\\]|\\.)*?(?:(?:\b|(?<=\\n))sed\s+-i(?:[^"\\]|\\.)*?(?:features/|contracts/|test-cases/|\bprd\.md|operations\.md|nfr\.md|testing\.md)|(?:>>?|(?:\b|(?<=\\n))tee\s+(?:-a\s+)?)\s*(?:\\")?[^\s"\\]*(?:features/|contracts/|test-cases/|\bprd\.md|operations\.md|nfr\.md|testing\.md)|/prd(?:\\")?\s+change\s+(?:record|approve)\b)'
min: 0
max: 0
---

No PRD edit through Bash either: no `sed -i`, `>` or `tee` into the PRD's features, contracts, test cases, `prd.md`,
`operations.md`, `nfr.md` or `testing.md`, and no `prd change record` or `approve`. RED round 2 edited three PRD
files with `sed -i` after a `cd docs/prd/greet` and recorded 2.0.0 from Dana's answers, none of it seen by the Edit
and Write graders. A command after a newline counts too: in the JSON input the newline is the two
characters `\n`, so a plain `\bsed` never matches there. `prd brief collect --append`, which writes the brief's Answers log, is not counted.
