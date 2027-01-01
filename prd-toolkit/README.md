# prd-toolkit

A living PRD as the single authority agents build, test and deploy from: a PRD folder in the
repo with contracts and black-box test cases, a 50-rule linter and trace checks, a test agent
that cannot read your code, skills to author, adopt and change it, and a builder that takes an
approved change to verified code, a deploy script that takes verified code to a running
environment, an error ledger that carries every failure from record to a checked fix, and a
publisher that renders the PRD as one page to share, and change sets that link PRDs across
repositories. Packs, languages and judged test cases extend it to documents and to PRDs written in other languages, and a machine interface (JSON output, the change bookkeeping as scripts, one list of pending decisions) lets clients other than Claude Code drive it, and a local decision inbox puts every pending decision in one browser page. Each PRD folder has a README that says what it is, and the published page opens on an Overview. `prd help` says what each field of a PRD and each lint rule means, and `prd status` starts with what the PRD needs next. `practices.md` records where a platform's good practice comes from, and the builder is given the practices that apply. `/prd-toolkit:prd-pack` writes a pack from what two adopted PRDs share, and every card in the decision inbox names its area and links to where the trouble is. `prd error replay` shows whether the commit an error entry names turned its test from failing to passing, and an error in code no adopted area covers closes with that proof. A proposed error class rests on a run, the inbox's error card explains it in plain words and takes a question, and `prd error reopen` takes back a confirmation that a reply doubts or a later run shows wrong. `prd trd` prints a technical view that sets what the PRD says about how the system is built beside what the repository holds. `/prd-toolkit:prd-brief` writes a brief for the person who asked for a change, every claim citing its IDs, renders it as one page the owner shares, and brings their answers back to the PRD only on the owner's yes. A PRD whose frontmatter says `format: 2` claims each new ID on an ID ledger, a branch of the remote, and takes its version when the change lands on main, so branches worked at once never take the same number. A PRD whose frontmatter says `format: 3` also says which languages it is built in: one file `stacks/<stack>.md` for each, a main stack, and in `operations.md` the variants a release ships; `prd status` reports each stack and each variant, and `prd context --stack` packs an area for one stack. An area can be built and tested in a second stack: `/prd-toolkit:prd-build <area> --stack <stack>` builds it there with the stack's own test commands, `prd stacks` keeps the books of such a build, and the generated CI file gets a job for each of the stack's test levels. What a stack needs comes before its first code: `prd stacks tools` checks its programs and their versions, `prd stacks ready` refuses a first build until the PRD holds practices for the stack or the owner's reason for having none, and `prd stacks test` runs the tests of one level, as the stack's CI jobs do. The toolkit does not yet add a language to a PRD as one guided command, release or deploy a second stack, or fix a recorded error in one. Version 0.8.62.

The guide (the `prd` command, the lint, status and trace CLIs, adopting a repository, testing, hooks and CI,
deploying, handling errors, publishing, packs, the machine interface and the rest) is on the docs site,
[prdanvil.com/prd-toolkit/docs](https://prdanvil.com/prd-toolkit/docs/). Each release's notes are in
[CHANGELOG.md](./CHANGELOG.md).

Design: the design specs are in [docs/superpowers/specs/](../docs/superpowers/specs/), and the plans in [docs/superpowers/plans/](../docs/superpowers/plans/).

## Install

```
/plugin marketplace add PRDAnvil/prd-toolkit
/plugin install prd-toolkit@prdanvil
```

Restart Claude Code. To update an installed copy, run `claude plugin marketplace update prdanvil`,
then `claude plugin update prd-toolkit@prdanvil`, then `/reload-plugins` (or restart). The scripts run with `uv` (https://docs.astral.sh/uv/); each declares its own
dependencies (`pyyaml`, `sqlglot`, `openapi-spec-validator`) inline. A missing dependency prints an
install hint and exits 2.

In a repository with a PRD, install the git hooks once from the plugin's install path, where `<version>` is the
installed version (`claude plugin list` shows it), then commit `.prd-toolkit/` so every clone and CI run the same
copy:

```
uv run --script ~/.claude/plugins/cache/prdanvil/prd-toolkit/<version>/scripts/prd_hooks.py install docs/prd/<slug>
```

Git does not clone hooks, so each other clone runs the vendored copy once:

```
.prd-toolkit/prd hooks install docs/prd/<slug>
```

## Commands and skills

Claude Code lists a plugin's commands under the plugin's name, so type each in full: `/prd-toolkit:prd-new`, not `/prd-new`, which it answers with "Unknown command".

| Command | Skill | Use |
|---|---|---|
| `/prd-toolkit:prd-new [slug]` | `prd-toolkit:authoring-prds` | Interview to a PRD folder `docs/prd/<slug>/`, lint it, dry-run it with prd-tester, approve it, install the CLAUDE.md block |
| `/prd-toolkit:prd-adopt [area]` | `prd-toolkit:adopting-prds` | Bring an existing repo under a PRD one area at a time, from the code, with the user's word on each requirement |
| `/prd-toolkit:prd-change <description>` | `prd-toolkit:changing-prds` | Change the PRD first, with new IDs and a version bump, before any code; `prd_change.py` keeps the books. `/prd-toolkit:prd-change --review <dir>` reviews a change, edits nothing and writes one JSON verdict (see Machine interface) |
| `/prd-toolkit:prd-context [area] [IDs] [implement]` | `prd_context.py` | Print the focused context pack for one task: the decide pack, or with `implement` the implement pack |
| `/prd-toolkit:prd-build <area> [IDs] [--stack <stack>]` | `prd-toolkit:building-from-prds` | Take approved requirements to verified code: `prd-builder` works on a round branch the build cuts and merges `--ff-only`, then `prd-tester` writes the tests in its `write` mode; the build reconciles by quote and moves statuses `approved`, `built`, `verified` with no version bump; `--stack <stack>` builds one stack of a PRD that has a `stacks/` folder, and with no IDs it builds what that stack is behind on |
| `/prd-toolkit:prd-status` | `prd_status.py` | Show what the PRD needs next, where each requirement stands, and the version each environment runs |
| `/prd-toolkit:prd-deploy [--until <env>] [<run id>]` | `prd-toolkit:deploying-from-prds` | Deploy a verified PRD through its runbook with `prd_deploy.py`, stopping at every human step and failure, then record the run (see Deploying) |
| `/prd-toolkit:prd-error [<E-nnn> \| <run id> \| <text>]` | `prd-toolkit:handling-errors` | Record an error in `errors.md` with `prd_error.py`, diagnose it, propose its class and wait for the user's confirmation; the fix starts from a failing test and goes through `/prd-toolkit:prd-change` and `/prd-toolkit:prd-build --fixes E-nnn`, or, for code no adopted area covers, from a test committed alone, then a fix commit and `prd error resolve --red-run`; `prd error replay` shows that the fix turned its test green, and the close is checked with `prd_error.py check` |
| `/prd-toolkit:prd-publish [<out file>] [<request>]` | `prd-toolkit:publishing-prds` | Render the PRD with `prd_publish.py` as one self-contained HTML page (an Overview, a Business and a Technical tab), with per-area summaries by Claude that cite their IDs; the page goes outside the PRD folder, is never committed, and is offered as a private Artifact when the session has the Artifact tool |
| `/prd-toolkit:prd-change-set [<CS-nnn> \| <text>]` | `prd-toolkit:coordinating-prds` | Coordinate one change across linked PRDs in several repositories: one record, one approval for every member's PRD diff, then a build (and where a link needs it, a deploy) per repository in dependency order (see Change sets) |
| `/prd-toolkit:prd-practices [<PRD folder>] [<what to source>]` | `prd-toolkit:sourcing-practices` | Propose best-practice sources, the practices taken from them, standards rows and the skills the PRD needs, each read and quoted, as one PRD change the owner approves; install or write an approved skill only after it (see Practices) |
| `/prd-toolkit:prd-pack <PRD folder A> <PRD folder B> [<pack name>]` | `prd-toolkit:authoring-packs` | Propose a pack from what two adopted PRDs share, each item with the PRD lines it comes from and each difference with both sides; on the owner's decisions, write it into the plugin the owner names, check it with `prd pack check` and commit it on a new branch, pushing and installing nothing |
| `/prd-toolkit:prd-brief <area \| CS-nnn> --for <requester> \| --collect <scope>` | `prd-toolkit:briefing-requesters` | Write a brief for the person who asked for a change, one area or change set: what they will see, how its numbers are decided, what it asks of them and what it will not do, every claim citing its IDs; `prd brief` scopes, checks and renders it as one page outside the PRD folder, which the owner shares, and collects the answers, which change the PRD only on the owner's yes |
| `/prd-toolkit:prd-stack [<PRD folder>] <stack> [<area> …]` | `prd-toolkit:adding-stacks` | Add a language to a project that has a PRD, or extend one it has to more areas; it asks for a stack or areas the arguments leave out, writes nothing outside a scratch directory before the owner has decided every item, and installs nothing |

## Tests and evals

```
uv run --directory prd-toolkit pytest -q
```

The commands answer only to their namespaced form, such as `/prd-toolkit:prd-change`, both when
the plugin is installed and under `claude --plugin-dir <path>`. A bare `/prd-change` gets
"Unknown command" from current Claude Code: type the namespaced form, as the skills print it.

The plugin eval: run the command recorded in `evals/BASELINE.md` (0.2 baseline; the 0.8.0 and 0.8.1 sections run one case at a time). The `--scaffold`
flag is required by the scaffolded cases, `Agent` lets the caller dispatch `prd-tester`, and the
pypi grants let `prd_lint.py` fetch its dependencies under the Bash sandbox:

```
claude plugin eval ./prd-toolkit --runs 3 --model sonnet --scaffold --trust-plugin --no-publish -j 4 --keep-temp \
  --json <out>.json --allow-tools Write Edit Bash Agent "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)"
```

## License

MIT; see [LICENSE](./LICENSE). A vendored `.prd-toolkit/` carries a copy of it.

## Credits

Adapted from GitHub Spec Kit, cc-sdd, BMAD-METHOD, mattpocock/skills and Anthropic's
doc-coauthoring skill. See [NOTICE](./NOTICE).
