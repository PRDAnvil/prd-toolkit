# Adoption map

| Area | State | Boundary |
|---|---|---|
| lint-cli | adopted | `prd-toolkit/scripts/prd_lint.py`, `prd-toolkit/scripts/prdlint/__init__.py`, `prd-toolkit/scripts/prdlint/model.py`, `prd-toolkit/scripts/prdlint/markdown.py`, `prd-toolkit/scripts/prdlint/yamlload.py`, `prd-toolkit/scripts/prdlint/findings.py`, `prd-toolkit/scripts/prdlint/registry.py`, `prd-toolkit/scripts/prdlint/deps.py`, `prd-toolkit/scripts/prdlint/rules/__init__.py`, `prd-toolkit/scripts/prdlint/interface.py` |
| lint-structure | adopted | `prd-toolkit/scripts/prdlint/rules/structure.py` |
| lint-ids | adopted | `prd-toolkit/scripts/prdlint/rules/ids.py` |
| lint-testcases | adopted | `prd-toolkit/scripts/prdlint/rules/testcases.py` |
| lint-contracts | adopted | `prd-toolkit/scripts/prdlint/rules/contracts.py` |
| lint-registries | adopted | `prd-toolkit/scripts/prdlint/rules/registries.py`, `prd-toolkit/scripts/prdlint/rules/errors.py` |
| trace | adopted | `prd-toolkit/scripts/prd_trace.py`, `prd-toolkit/scripts/prdlint/trace.py`, `prd-toolkit/scripts/prd_git_hook.py`, `prd-toolkit/scripts/prdlint/githook.py`, `prd-toolkit/templates/hooks/**` |
| hooks-install | adopted | `prd-toolkit/scripts/prd_hooks.py`, `prd-toolkit/scripts/prdlint/hooks.py`, `prd-toolkit/scripts/prd_dispatch.py`, `prd-toolkit/scripts/requirements.txt` |
| context | adopted | `prd-toolkit/scripts/prd_context.py`, `prd-toolkit/scripts/prdlint/context.py` |
| status | adopted | `prd-toolkit/scripts/prd_status.py`, `prd-toolkit/scripts/prdlint/status.py`, `prd-toolkit/scripts/prd_block.py`, `prd-toolkit/templates/claude-block.md`, `prd-toolkit/scripts/prdlint/overview.py`, `prd-toolkit/templates/readme-prd.md`, `prd-toolkit/templates/readme-prds.md` |
| build-check | adopted | `prd-toolkit/scripts/prd_build_check.py`, `prd-toolkit/scripts/prdlint/buildcheck.py` |
| deploy | adopted | `prd-toolkit/scripts/prd_deploy.py`, `prd-toolkit/scripts/prdlint/deploy.py`, `prd-toolkit/scripts/prd_drift.py`, `prd-toolkit/scripts/prdlint/drift.py` |
| errors | adopted | `prd-toolkit/scripts/prd_error.py`, `prd-toolkit/scripts/prdlint/errors.py` |
| publish | adopted | `prd-toolkit/scripts/prd_publish.py`, `prd-toolkit/scripts/requirements-publish.txt`, `prd-toolkit/scripts/prdlint/publish.py`, `prd-toolkit/scripts/prdlint/diagrams.py`, `prd-toolkit/templates/publish/**` |
| briefs | adopted | `prd-toolkit/scripts/prd_brief.py`, `prd-toolkit/scripts/prdlint/brief.py`, `prd-toolkit/scripts/prdlint/rules/briefs.py`, `prd-toolkit/templates/brief/**` |
| links | adopted | `prd-toolkit/scripts/prd_links.py`, `prd-toolkit/scripts/prdlint/links.py`, `prd-toolkit/scripts/prdlint/changeset.py`, `prd-toolkit/scripts/prdlint/snapshot.py`, `prd-toolkit/scripts/prdlint/citations.py`, `prd-toolkit/scripts/prdlint/rules/links.py` |
| tester-guard | adopted | `prd-toolkit/scripts/prd_tester_guard.py`, `prd-toolkit/hooks/**` |
| gates | adopted | `prd-toolkit/scripts/prd_gates.py`, `prd-toolkit/scripts/prdlint/gates.py`, `prd-toolkit/scripts/prdlint/formserver.py`, `prd-toolkit/scripts/prd_confirm.py`, `prd-toolkit/scripts/prdlint/confirm.py`, `prd-toolkit/templates/gates/**`, `prd-toolkit/templates/confirm/**` |
| change | adopted | `prd-toolkit/scripts/prd_change.py`, `prd-toolkit/scripts/prdlint/change.py`, `prd-toolkit/scripts/prdlint/change_approve.py` |
| judge | adopted | `prd-toolkit/scripts/prd_judge.py`, `prd-toolkit/scripts/prdlint/judge.py`, `prd-toolkit/templates/judge/**` |
| packs | adopted | `prd-toolkit/scripts/prdlint/packs.py`, `prd-toolkit/scripts/prdlint/languages.py`, `prd-toolkit/scripts/prdlint/rules/packs.py` |
| commands | adopted | `prd-toolkit/commands/**` |
| agents | not started | `prd-toolkit/agents/**` |
| prd-grammar | adopted | `prd-toolkit/references/clarify-categories.md`, `prd-toolkit/references/contract-types.md`, `prd-toolkit/references/ears.md`, `prd-toolkit/references/quality-checklist.md`, `prd-toolkit/references/test-levels.md`, `prd-toolkit/references/prd-format.md`, `prd-toolkit/templates/prd/**` |
| adding-stacks | not started | `prd-toolkit/skills/adding-stacks/**` |
| adopting-prds | not started | `prd-toolkit/skills/adopting-prds/**` |
| authoring-packs | not started | `prd-toolkit/skills/authoring-packs/**` |
| authoring-prds | not started | `prd-toolkit/skills/authoring-prds/**` |
| building-from-prds | not started | `prd-toolkit/skills/building-from-prds/**` |
| changing-prds | not started | `prd-toolkit/skills/changing-prds/**` |
| coordinating-prds | not started | `prd-toolkit/skills/coordinating-prds/**` |
| deploying-from-prds | not started | `prd-toolkit/skills/deploying-from-prds/**` |
| handling-errors | not started | `prd-toolkit/skills/handling-errors/**` |
| publishing-prds | not started | `prd-toolkit/skills/publishing-prds/**` |
| briefing-requesters | not started | `prd-toolkit/skills/briefing-requesters/**` |
| sourcing-practices | not started | `prd-toolkit/skills/sourcing-practices/**` |
| testing-from-prds | not started | `prd-toolkit/skills/testing-from-prds/**` |
| release | adopted | `prd-toolkit/.claude-plugin/**`, `prd-toolkit/README.md`, `prd-toolkit/CHANGELOG.md`, `prd-toolkit/LICENSE`, `prd-toolkit/NOTICE`, `prd-toolkit/pyproject.toml`, `prd-toolkit/uv.lock`, `.claude-plugin/marketplace.json`, `README.md` |
| help | adopted | `prd-toolkit/scripts/prd_help.py`, `prd-toolkit/scripts/prdlint/helpcat.py`, `prd-toolkit/references/help/**` |
| status-next | adopted | `prd-toolkit/scripts/prdlint/nextpart.py` |
| practices | adopted | `prd-toolkit/scripts/prd_practices.py`, `prd-toolkit/scripts/prdlint/practices.py`, `prd-toolkit/scripts/prdlint/rules/practices.py` |
| pack-authoring | adopted | `prd-toolkit/scripts/prd_pack.py`, `prd-toolkit/scripts/prdlint/packcompare.py`, `prd-toolkit/scripts/prdlint/packcheck.py` |
| card-context | adopted | `prd-toolkit/scripts/prdlint/cardcontext.py` |
| standards-run | adopted | `prd-toolkit/scripts/prdlint/standardsrun.py` |
| launcher | adopted | `prd-toolkit/scripts/prd` |
| hook-shims | adopted | `prd-toolkit/scripts/prdlint/hookshims.py` |
| inbox-cards | adopted | `prd-toolkit/scripts/prdlint/inboxcards.py` |
| context-notes | adopted | `prd-toolkit/scripts/prdlint/contextnotes.py` |
| eval-scaffolds | adopted | `prd-toolkit/evals/scaffolds/install_files.py` |
| tester-paths | adopted | `prd-toolkit/scripts/prdlint/testerpaths.py` |
| error-replay | adopted | `prd-toolkit/scripts/prdlint/errorreplay.py` |
| error-reopen | adopted | `prd-toolkit/scripts/prdlint/errorreopen.py` |
| trd | adopted | `prd-toolkit/scripts/prd_trd.py`, `prd-toolkit/scripts/prdlint/trd.py` |
| edit-hook | adopted | `prd-toolkit/scripts/prd_edit_hook.py` |
| site-docs | adopted | `scripts/site_docs.py` |
| stacks | adopted | `prd-toolkit/scripts/prdlint/stacks.py`, `prd-toolkit/scripts/prdlint/rules/stacks.py`, `prd-toolkit/scripts/prd_stacks.py`, `prd-toolkit/scripts/prdlint/projectrun.py` |
