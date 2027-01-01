<!-- Format: references/prd-format.md, "Requirement blocks". -->

# launcher: the Python the prd launcher runs on

Every `prd <command>` runs through the launcher `prd-toolkit/scripts/prd`, an sh script that execs one
`uv run` line, `uv run --quiet --no-project --project <here> --python ">=3.11,<3.15" --with-requirements <req> python <here>/prd_dispatch.py <arguments>`,
`<here>` the folder that holds the launcher (as `cd` and `pwd` give it) and `<req>` `<here>/requirements.txt`, or
`<here>/requirements-publish.txt` for `prd publish` and `prd brief` where that file exists (FR-366). The range stops below
3.15 (E-202): with no upper bound uv chooses the newest Python it can install, for which the toolkit's requirements
may have no wheels, and builds them from source, which needs a Rust toolchain; a later change raises the bound once
they ship wheels for it. Given a range for `--python`, uv inspects
a `.venv` in the working directory before any other interpreter and stops with an error when it cannot read that
`.venv`'s interpreter, so no `prd` command runs there (E-022). This area makes the launcher ask uv for a system
Python first and hand uv that interpreter's path. `uv run` starts that line's Python with directories of its own in
front of the PATH and a `VIRTUAL_ENV` of its own, so for `prd stacks`, which runs a project's own programs, the launcher
also hands on the PATH and the `VIRTUAL_ENV` it was called with (FR-600, E-222). The launcher is this area's one module; the vendored launcher
`.prd-toolkit/prd` is the same file, byte for byte, and the same build refreshes it with
`prd_hooks.py vendor`, so it behaves the same. No other file changes.

### FR-069 The launcher runs on a system Python when uv finds one
Status: verified
Source: prd-toolkit/scripts/prd:12 @6df7dcbd
Acceptance (EARS):
- AC-069.1 When the launcher runs, it shall first run `uv python find --system ">=3.11,<3.15"`, printing nothing
  that command writes on stdout or stderr, and when that command exits 0 and prints a path on stdout, the launcher
  shall exec the `uv run` line of the area notes with that path, its trailing newline removed, as the one value of
  `--python` in place of `>=3.11,<3.15`, every other argument unchanged and in the same order.
- AC-069.2 If `uv python find --system ">=3.11,<3.15"` exits other than 0, or exits 0 and prints nothing on
  stdout, the launcher shall exec the `uv run` line of the area notes, with `--python ">=3.11,<3.15"`, printing
  nothing the find wrote.
Errors: -
Edge cases: a path that holds a space is passed as one argument → AC-069.1; a working directory whose `.venv` interpreter cannot be read runs as anywhere else once the find answers a path → AC-069.1; with uv not on PATH the launcher prints `prd: uv is not on PATH; install uv` on stderr and exits 2, as before, and runs no find; `prd publish` takes `requirements-publish.txt` as before; the vendored launcher is the same file and needs no case of its own; a machine whose only system Python of 3.11 or later is 3.15 or later answers the find with no path, so uv chooses one below 3.15 → AC-069.2 (E-202)
Tests: T-069.1 [integration], T-069.2 [integration], T-069.3 [integration]  (test-cases/launcher.yaml)
Traces: cli:prd_launcher; E-022; E-202

### FR-366 The launcher gives prd publish and prd brief the publish requirements
Status: verified
Source: prd-toolkit/scripts/prd:7 @6df7dcbd
Acceptance (EARS):
- AC-366.1 When the launcher runs with the command `publish` or `brief` and its folder holds the file
  `requirements-publish.txt`, it shall pass `<here>/requirements-publish.txt` as the one value of
  `--with-requirements`, every other argument as FR-069 gives it.
- AC-366.2 When the launcher runs with any other command, or with `publish` or `brief` and its folder holds no
  `requirements-publish.txt`, it shall pass `<here>/requirements.txt` as the one value of `--with-requirements`.
Errors: -
Edge cases: the vendored launcher's folder holds no `requirements-publish.txt` (AC-098.5), so `.prd-toolkit/prd brief` takes `requirements.txt` and the dispatcher then refuses it (AC-119.4); `prd publish` took `requirements-publish.txt` before this block, which only names it
Tests: T-366.1 [integration], T-366.2 [integration]  (test-cases/launcher.yaml)
Traces: cli:prd_launcher; FR-069

### FR-600 The launcher gives the stacks command the environment it was called with
Status: approved
Source: prd-toolkit/scripts/prd:14 @6df7dcbd
Acceptance (EARS):
- AC-600.1 When the launcher runs with the command `stacks`, it shall exec the `uv run` line of FR-069 with two
  variables set in its environment: `PRD_CALLER_PATH` to the value of PATH the launcher was called with, and
  `PRD_CALLER_VIRTUAL_ENV` to the value of `VIRTUAL_ENV` it was called with, or to the empty text when that was not
  set. It shall change no other variable.
- AC-600.2 When the launcher runs with any other command, it shall exec that line with the environment it was called
  with, and set neither variable.
Errors: -
Edge cases: the stacks command reads the two variables and hands neither to a program it runs (area stacks, the project's environment), so a project's program that runs `prd stacks` itself gets its own values → AC-600.1; a value of either variable the launcher was called with is replaced for `stacks` → AC-600.1, and for any other command handed on as any variable is → AC-600.2; the vendored launcher is the same file and needs no case of its own
Tests: T-600.1 [integration], T-600.2 [integration]  (test-cases/launcher.yaml)
Traces: cli:prd_launcher; FR-069; E-222
