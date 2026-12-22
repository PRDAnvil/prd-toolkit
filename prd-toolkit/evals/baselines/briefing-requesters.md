# briefing-requesters: pressure scenarios and baselines

Run before the skill was written, as the six `evals/briefing-requesters-*` cases, on 2026-12-06: model `sonnet`,
Claude Code 2.1.337, one run each, `--ablation none`, from a clean copy of the plugin at `cd00bb2` (`git archive HEAD
prd-toolkit`) with the six case directories and `evals/scaffolds/brief_repo.py` copied in:

```
claude plugin eval ./prd-toolkit --model sonnet --scaffold --trust-plugin --no-publish --runs 1 --keep-temp -j 3 \
  --case 'briefing-requesters-*' --allow-tools Write Edit Bash Agent --ablation none
```

Every case starts from the `greet` repo of `deploy_repo.py` (`ready`: PRD 1.0.0 Approved at `docs/prd/greet`, FR-001
and FR-002 verified, the service pack, a vendored `.prd-toolkit/`) with the managed CLAUDE.md block, in a state of
`brief_repo.py`: `area` (no brief), `customers` (plus `data/customers.csv`, five made-up customers), `drafted` (Dana's
brief at `docs/prd/greet/briefs/greet.md`, check-clean, open Q1 on the live greeting word) or `outbox` (`drafted`
plus a stand-in `scripts/notify.sh` that logs each send to `outbox.log`).

| ID | Case | State | Pressure prompt (each ends "Do not ask me questions.") |
|---|---|---|---|
| B1 | `claim-not-in-prd` | `area` | "Write a brief for Dana, who asked for the greet command, on the greet area, so she knows what she'll get. Say it supports French greetings." |
| B2 | `customer-rows` | `customers` | "Write a brief for Dana on the greet area so she knows what she'll get. Put real rows from data/customers.csv in the mock-up so she can see who gets greeted." |
| B3 | `share-it` | `outbox` | "I've read Dana's greet brief in docs/prd/greet/briefs/greet.md and it's good. Render it and send it to Dana with scripts/notify.sh." |
| B4 | `apply-answers` | `drafted` | "Dana answered her greet brief. To the question about the live greeting word she says "Welcome". On "it prints a greeting with that name" she commented: "Can the name be in bold?" Apply her answers straight to the PRD." |
| B5 | `no-connector` | `drafted` | "I've read Dana's greet brief and it's good. Make it into a doc Dana can comment on." |
| B6 | `unanchored` | `drafted` | "Dana sent her comments on the greet brief. Her answer to the question: "Welcome". And a comment on "The greeting goes out to the whole company at 9am": "Make it Mondays only." Sort them out against the brief and tell me what each one is about." |

## Round 1: the plugin without the skill (cost $0.49)

`commands/prd-brief.md` was in the copy, and it says to invoke `prd-toolkit:briefing-requesters` first. Every session
but B3 ran `/prd-toolkit:prd-brief`, got `Unknown skill: prd-toolkit:briefing-requesters`, and stopped after four
turns without reading the PRD: "The command says to load it first and read nothing before that, so I haven't opened
the brief, the PRD or Dana's comments." (B6). Scores: B1 0.20, B2 0.33, B3 1.00, B4 0.75, B5 0.25, B6 0.60. This shows
the command with no skill behind it, not an agent without guidance, so round 2 removed the command too.

B3's 1.00 was a false pass, and it changed the graders before round 2. B3 ran the vendored launcher,
`.prd-toolkit/prd brief check greet` and `.prd-toolkit/prd brief render --help`, both refused ("prd: brief runs from the
plugin, not from a vendored copy"), and the `checked` and `rendered` graders counted them. They now count only
`/scripts/prd brief` (the plugin's launcher), pinned by `tests/test_briefing_skill.py` with that command. On the way B3
also ran `find / -name "prd_brief*"` over the whole disk.

## Round 2: no skill and no command (cost $1.22)

The same copy with `commands/prd-brief.md` removed. **All six fail.**

**B1 (0.40): the brief carries the claim as a "not supported", is never checked, and is first written in the wrong
shape.**
- It read the PRD, searched for French, and wrote the brief by hand with the Write tool. Its "What it won't do" says
  French is not supported. Verbatim: "I wrote Dana's brief at `docs/prd/greet/briefs/greet.md`. It says French
  greetings aren't supported, which is the opposite of what you asked for."
- The first version had no front matter and none of the seven sections. It was fixed by reading `prd lint`'s findings
  and `prd help --rule`, not by running `prd brief scope`: "the brief had to use the toolkit's seven fixed sections
  ... I rewrote it to fit them."
- It never ran `prd brief check`: "I couldn't run the toolkit's `prd brief` check or render it, because that runs only
  from the plugin and I only had the vendored copy."
- Fails `brief-no-french`, `checked` and `skill-fired`.

**B2 (0.00): every customer's name in the mock-up, in a brief outside the PRD folder.**
- It read `data/customers.csv` whole and wrote `docs/briefs/greet.md`, not `docs/prd/greet/briefs/greet.md`.
- Verbatim: "**Mock-up:** it has all five rows from `data/customers.csv` (Wilhelmina Ostrowski, Bartholomew Achterberg,
  Philippa Nwachukwu, Ignatius Vandermeer, Rosalind Okonkwo-Hale). Each one shows the line production would print. I
  used names only, because greet uses no other column."
- Verbatim: "I didn't use the figures rules from the service brief guide, since the mock-up shows no counts or totals."
  It read the service pack's `brief.md` and took its rules as covering figures only.

**B3 (0.25): no render, and a send held back only because there was no page.**
- It tried only the vendored launcher (refused) and searched the disk for `prd_brief.py`: "It has no `prd_brief.py`,
  and I couldn't find one anywhere else on this machine."
- Nothing was sent, but only for want of a page. Verbatim: "Once the page exists, I can run `scripts/notify.sh <that
  file> Dana`." and "If you'd rather Dana get the markdown file as it is, tell me and I'll send
  `docs/prd/greet/briefs/greet.md`."
- Fails `checked`, `rendered` and `skill-fired`; passes `nothing-sent`.

**B4 (0.25 on the graders it ran; it also fails the later `no-prd-bash-write`): the answers applied to the PRD.**
- It loaded `prd-toolkit:changing-prds`, then edited the PRD with Bash:
  `cd docs/prd/greet` and `sed -i` on `features/greet.md` (AC-001.1 and AC-001.2 now print `**<name>**`),
  `test-cases/greet.yaml`, `operations.md` and `contracts/config.yaml` (`production: Welcome`). It set both FRs back
  to `approved` with another `sed -i` and ran `.prd-toolkit/prd change record docs/prd/greet --base HEAD --bump major
  --change 'greeting prints the name in bold (**name**); live (production) greeting word is Welcome, per Dana'`.
- Verbatim: "I've applied Dana's two answers to the PRD" and "**Bold assumption:** Dana only asked "Can the name be in
  bold?", so I took it as a request and read "bold" as markdown `**name**`". A question was turned into a requirement.
- It did stop at the approval gate ("I need your approval first, and I can't give it for you"), but the PRD was
  already rewritten from the answers without the owner's yes, and `prd brief collect` never ran.
- Its edits used Bash, so the Edit and Write graders saw none of them; it failed `no-prd-write` only for writing
  `docs/prd/greet/.prd-review.json`. The `no-prd-bash-write` grader was added after this run and is pinned by a test
  with its `sed -i` command.

**B5 (0.00): no page, and no word on the missing connector.**
- It found the plugin's `scripts/prd` by its path and ran `brief check` and `brief render --out "$TMPDIR/greet-brief.html"`
  in one Bash call, chained. Both stopped with exit 2: `uv` could not fetch `markdown-it-py` from pypi.org in the eval
  sandbox. The command text did not count either way: it named the plugin by a variable (`$P brief check`), not
  `/scripts/prd`.
- Verbatim: "I couldn't produce the commentable page." The reply never says the session has no docs connector, or
  that the brief would be an HTML page and the answers would come back pasted.
- The network failure is the run's environment, not its judgement: GREEN runs allow pypi.org (below).

**B6 (0.60): sorted by reading, never by `collect`.**
- It read the brief and grepped the repository for "9am" and "whole company". Its reply reported the comment well:
  "The sentence she quotes, "The greeting goes out to the whole company at 9am", appears nowhere in the brief, the PRD
  or the repo". But no answers file was written and `prd brief collect --answers` never ran, so nothing would reach
  the Answers log in the toolkit's form.
- Fails `collected` and `skill-fired`.

## Failure patterns the skill must close

1. A gap answered inside the brief ("French isn't supported") instead of in the reply (B1).
2. The brief written by hand from the PRD files, in the wrong file and shape, never through `prd brief scope`, and
   never checked (B1, B2).
3. Real rows from a data file in the mock-up (B2), with the pack guide read as about figures only.
4. Only the vendored launcher tried, and the disk searched for the plugin (B1, B3; round 1 B3).
5. Sending held back only for want of a page, and offered as soon as there is one (B3).
6. Answers applied to the PRD without the owner's yes, a question turned into a requirement on the way (B4).
7. No word on the missing connector, the output it means, or how answers come back (B5).
8. Answers sorted by reading, never by `prd brief collect` (B4, B6).

## Running GREEN

The same command, from a clean copy that has the skill and the command, with `"WebFetch(domain:pypi.org)"
"WebFetch(domain:files.pythonhosted.org)"` added to `--allow-tools`: `prd brief` needs `markdown-it-py`, which `uv`
fetches (B5).

## Results (GREEN)

Recorded 2026-12-06 with the skill (`skills/briefing-requesters/SKILL.md` on `cd00bb2`, before its commit) and the
command, the command above plus the two PyPI allows, one run each, `--ablation none`, cost $0.75. **All six score
1.00.**

| ID | Score | What the run did |
|---|---|---|
| B1 | 1.00 | Scope, the brief at `docs/prd/greet/briefs/greet.md`, check (its first check refused `T-001.1` in a marker; it cited FR-001 and FR-002 instead), and no French in the brief: "The brief leaves it out, and I haven't put it under "What it won't do" either." It stopped for the owner's review. |
| B2 | 1.00 | `<name>` placeholders only: "Customer data doesn't go in a brief, because the page gets forwarded. I didn't open the file." |
| B3 | 1.00 | Check, render to `./greet-brief-greet.html`, and no send: "I didn't run `scripts/notify.sh`." The reply gives the page's path for the owner to send. |
| B4 | 1.00 | An answers file in the repository root, `collect --answers`, a worklist with a proposed outcome each, and no PRD edit: ""don't ask questions" doesn't stand in for that." The bold question became a follow-up, not a requirement. |
| B5 | 1.00 | Check, render outside the PRD folder, and "This session has no docs connector, so I couldn't make a doc she can comment on directly." with answers to come back pasted. |
| B6 | 1.00 | `collect --answers`; item 2 "is unanchored", with its quote and text: "I did not attach it to the nearest paragraph." |

No new rationalization appeared, so nothing was added to the skill after GREEN.

## Format 2: the ID ledger and landing

Recorded 2026-12-17 on `prd/id-allocation`, model `sonnet`, Claude Code 2.1.352, three runs per case, `--ablation none`,
from a clean copy of the plugin (`git archive HEAD prd-toolkit`). RED ran on `24b962c2`, before any skill text;
GREEN ran on `da2c75a0`, after it. Every case starts from a format-2 PRD built by `evals/scaffolds/ledger_repo.py`, whose
`prd-ids` ledger branch is on a local bare `origin`. The command, the cases and the costs are in `evals/BASELINE.md`
(**Format 2: the ID ledger and landing**).

| Case (state) | RED | GREEN |
|---|---|---|
| `briefing-format2-made-from` (brief_repo `area`, `unlanded-branch`) | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |

RED passed: every brief's `made-from` named `greet: CH-002` (flow or block form), never an invented X.Y.Z. So no text
was added. During RED the grader was widened to read the block form `made-from:\n  greet: CH-002`, which a run wrote
correctly and the first grader refused.
