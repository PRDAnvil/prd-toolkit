# CLAUDE.md

Guidance for Claude Code in this repository.

## Project

This repository is **prd-toolkit**, a Claude Code plugin that keeps a living PRD as the single
authority agents build, test and deploy from. It is also its own marketplace, `prdanvil`
(`.claude-plugin/marketplace.json`). It moved here from `ihistand/claude-plugins` on 2026-11-10, with
its history.

```
.claude-plugin/marketplace.json   the prdanvil marketplace (one plugin, source ./prd-toolkit)
prd-toolkit/                      the plugin: skills, agents, commands, scripts, templates, packs, tests
docs/prd/prd-toolkit/             the toolkit's own PRD
.prd-toolkit/                     the vendored copy the git hooks and CI run
docs/superpowers/                 design specs and plans, one per release
scripts/ci-local.sh               runs the PR workflow's jobs locally, the way CI does
```

The toolkit is authored in place. Its skills share scripts, templates and references and are
useless apart.

Claude Code loads plugin skills only as `skills/<name>/SKILL.md`; a flat `skills/<name>.md` is
ignored.

## What may change

The toolkit is under a feature freeze. A change needs one of three reasons:

1. **An adopting project hit an error.** One that blocks its work goes first.
2. **The toolkit found an error in itself** during work already allowed. Don't go looking for more:
   adopt no new areas of the toolkit, and start no reviews to find errors.
3. **The owner approved a feature that real work asked for.** The approval is on the feature's GitHub
   issue before the build starts.

Anything else waits. Say so, and don't build it. If you can't name the reason, ask the owner.

**Releases go out in batches, at most one a week.** Before you release, check the date of the last
one. A fix ships on its own only when an adopting project is stuck without it. Each changelog entry
names its reason.

## Tests

```bash
uv run --directory prd-toolkit pytest -q -n auto tests --ignore tests/prd   # unit
uv run --directory prd-toolkit pytest -q -n auto tests/prd                  # integration (prd-tester's)
scripts/ci-local.sh                                                         # every CI job, as CI runs it
scripts/ci-local.sh --narrow                                                # the same, integration narrowed to the branch
```

`--narrow` (or `CI_LOCAL_NARROW=1`) runs every job, but `test-integration` runs only the
`tests/prd` files of the areas the branch touches against `origin/main` (Boundary, `features/`,
`test-cases/` or the area's own test files), plus the site-docs tests; a shared file (`contracts/`,
`testing.md`, `pyproject.toml`, `uv.lock`, a non-test file under `tests/`, a support file other areas
import, a script no adopted area claims) runs all of `tests/prd`. It prints the files it chose and
`test-integration pass (narrowed)`: a narrowed pass is not a full one, and the PR's CI still runs
the whole suite. `scripts/ci_local_narrow.py` holds the rules.

Run one test command at a time: the unit, integration and `ci-local.sh` runs share
`prd-toolkit/.uv-test-cache`, and two at once crash at session finish.

Never edit a test that cites a non-unit T-id (`@prd T-…`): those are prd-tester's.

## The vendored copy

`.prd-toolkit/` must match the plugin byte for byte (`test_vendored_copy.py`). After a change to a
file vendoring copies, refresh it with:

`uv run --script prd-toolkit/scripts/prd_hooks.py vendor docs/prd/prd-toolkit`

Commit the refresh in the same commit. Never edit it by hand, and never run `prd_hooks.py install`
on this repository.

## Versions

A release bumps three places together: `prd-toolkit/.claude-plugin/plugin.json`, the
`marketplace.json` entry, and `.prd-toolkit/VERSION` (written by `vendor`). The newest
`prd-toolkit/tests/test_release_*.py` pins the current version. The toolkit stays below 0.9 while
packs declare `toolkit: ">=0.8.0,<0.9"`.

## Skills design

Skills enforce discipline, not just inform:

- They hold up against rationalization, especially under time pressure.
- They carry Red Flags and Common Rationalizations sections.
- They use non-negotiable language, and name the related skills they chain to.

## Git workflow

- **Author:** Ivan Histand <ivan@badgeretl.com>, set in this clone's `git config`.
- **Branch:** `main` is production, and users install from it. Work goes on a branch and lands by
  pull request.
- **Commits** cite the PRD IDs they touch (`Refs: FR-012`), or `Refs: none (no behaviour change)`.
- **Hooks:** never `--no-verify`, and never bare `git stash`.
- **ID claims.** On a format-2 PRD, `prd change ids claim` (and `ids next` and `prd error new`, which call it)
  pushes one commit to the `prd-ids` branch of the claim remote each time it gives an ID. That push is the
  claim, and it needs no separate word from the owner. It carries only the ID, the date and the word `claim`.
  No other push is covered, and nobody pushes to `prd-ids` by hand. A session whose harness blocks that push
  stops and asks; it never uses a number it did not claim.
- **Check ranges:** `.prd-toolkit/prd error check docs/prd/prd-toolkit <range>` over a range that spans c8f48cf (the move's SHA rewrite) reports `Detected: changed` on older entries; start the range after it. One that spans 6dd070a2 or 2c109dfb (adoption tester commits that cited unconfirmed entries) reports four `changes code and cites` findings for E-095, E-096, E-097 and E-103, kept by design (E-113); start it at 2c109dfb or later, or name them in the PR. One that spans 343a4880 (a ticket key removed from two Detected lines) reports `Detected: changed` on E-113 and E-114; start it at 343a4880 or later, or name them in the PR. One that starts before 24731a57 (the merge of #121) spans e1e2bb4a, 81eb1290 and f3305898 (the merges of main into the judge and deploy adoption branches, which renumbered those branches' entries, first to E-128 to E-132 because main had taken E-121 to E-127, then the deploy branch's to E-133 to E-138 because the judge adoption had taken E-128 to E-132). It reports `Detected: changed` on E-121 to E-125 and E-128 to E-133, `Confirmed: changed` on E-124 and E-128 to E-133, and `Classification: changed after Confirmed:` on E-128, E-129, E-130 and E-132, beside `E-138: PRD 20.2.1 has no changelog row`: E-138's resolution keeps 20.2.1, the version its fix was built under, which shipped inside 20.3.0 with no row of its own. Start it at 24731a57 or later, or name them in the PR. One that spans c2ed96f7 (the merge of main into the replay branch, which renumbered that branch's E-128 and E-129 as E-139 and E-140 because main had taken E-128 to E-138) reports `Detected: changed` on E-128 and E-129, and `Classification: changed after Confirmed:` and `Confirmed: changed` on E-128; start it at c2ed96f7 or later, or name them in the PR. One that spans 27194b7f (the merge of main into the briefs branch, which renumbered that branch's E-121 to E-133 because main had taken E-121) reports `Detected: changed` and `Confirmed: changed` on E-121; start it at 27194b7f or later, or name them in the PR. One that spans 6b40fe85 (the second merge of main into the briefs branch, which renumbered that branch's E-133 to E-139 as E-139 to E-145 because main had taken E-133 to E-138) reports `Detected: changed` and `Confirmed: changed` on E-133 to E-139, and `Classification: changed after Confirmed:` on E-134 and E-136 to E-139; start it at 6b40fe85 or later, or name them in the PR. One that spans 797b3f8a (the third merge of main into the briefs branch, which renumbered that branch's E-139 to E-145 as E-141 to E-147 because main had taken E-139 and E-140) reports `Detected: changed` on E-139 to E-145, `Confirmed: changed` on E-140 to E-145, and `Classification: changed after Confirmed:` on E-139, E-140 and E-143 to E-145; start it at 797b3f8a or later, or name them in the PR. One that spans ae55e0aa (the fourth merge of main into the briefs branch, which renumbered that branch's E-141 to E-147 as E-148 to E-154 because main had taken E-141 to E-147 for links) reports `Detected: changed`, `Confirmed: changed` and `Classification: changed after Confirmed:` on E-141 to E-147, beside main's own findings from 5f782e71 (`Detected: changed` on E-139 to E-143, `Classification: changed after Confirmed:` and `Confirmed: changed` on E-142, and `changes code and cites` on E-141, E-142, E-143 and E-145); start it at ae55e0aa or later, or name them in the PR. One that spans 0b6b3565 (the merge of main into the T-378.5 branch, which renumbered that branch's E-185 and E-186 as E-189 and E-190 because main had taken E-185 to E-188) reports `Detected: changed` and `Confirmed: changed` on E-185 and E-186, and `Classification: changed after Confirmed:` on E-186; start it at 0b6b3565 or later, or name them in the PR. One that spans 281a2398 (the merge of #173 into the E-191 branch, which renumbered that branch's E-191 as E-192 because #173 had taken E-191) reports `Detected: changed`, `Confirmed: changed` and `Classification: changed after Confirmed:` on E-191; start it at 281a2398 or later, or name them in the PR.

## Writing

Omit needless words, use the active voice, and be specific.

<!-- prd-toolkit:start -->
## Product requirements (by prd_block.py; do not edit)

The PRD at `docs/prd/prd-toolkit` (version 50.0.0) is the authority.

- To learn what an area does, run `/prd-toolkit:prd-context <area>` and work from its pack; read
  whole PRD files only to edit them. Build an approved change with
  `/prd-toolkit:prd-build <area> <IDs>`. Code implements the PRD; it never defines behaviour the PRD
  lacks.
- Every behaviour change in an adopted area starts with `/prd-toolkit:prd-change`, before code; one
  to a cited item, with `/prd-toolkit:prd-change-set`.
- Gap rule: if the PRD is silent on what you need, stop and raise it with
  `/prd-toolkit:prd-change`. Do not guess or read the code to fill the gap.
- Deploy with `/prd-toolkit:prd-deploy`; never run a runbook command yourself.
- A bug, a failing test, an error or a failed deploy goes to `/prd-toolkit:prd-error` (skill
  `prd-toolkit:handling-errors`) before any code changes.
- Commits cite IDs: `Refs: FR-012`.
- Install the hooks once per clone:
  `.prd-toolkit/prd hooks install docs/prd/prd-toolkit`.
- Lint runs inside the prd-toolkit skills; after any PRD edit, finish through
  `/prd-toolkit:prd-change`.

Required skills:
- `superpowers:writing-skills` for a change to `prd-toolkit/skills/**`
- `superpowers-developing-for-claude-code:developing-claude-code-plugins` for a change to the plugin's layout or manifests
- `superpowers:test-driven-development` for any code change
- `superpowers:systematic-debugging` for a bug or a failing test
- `superpowers:verification-before-completion` for a claim that work is done
- `superpowers:writing-plans` for planning a change

Adopted areas: lint-cli, lint-structure, lint-ids, lint-testcases, lint-contracts, lint-registries, trace, hooks-install, context, status, build-check, deploy, errors, publish, briefs, links, tester-guard, gates, change, judge, packs, commands, prd-grammar, release, help, status-next, practices, pack-authoring, card-context, standards-run, launcher, hook-shims, inbox-cards, context-notes, eval-scaffolds, tester-paths, error-replay, error-reopen, trd, edit-hook, site-docs, stacks
<!-- prd-toolkit:end -->
