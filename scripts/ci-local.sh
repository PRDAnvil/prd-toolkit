#!/usr/bin/env bash
# ci-local.sh [--narrow] [base] - run the PR workflow's jobs locally, the way CI does.
#
# Reads .github/workflows/prd-toolkit.yml and runs each job's `run:` steps
# (`uses:` steps are skipped; uv and git are already here) from the repo root
# of the checkout this script sits in. Each job's steps run as one bash script
# with `set -e`, so the first failing step fails the job.
#
# CI parity: each job gets its own fresh empty HOME (so nothing under the real ~/.claude
# or other dotfiles leaks in, and nothing one job writes there reaches the next)
# and a clean environment. Only PATH, TMPDIR, LANG,
# UV_CACHE_DIR (default $HOME/.cache/uv), UV_PYTHON_INSTALL_DIR (default
# $HOME/.local/share/uv/python) and npm_config_cache (default ~/.npm)
# of the real environment are kept, so runs stay fast. uv's managed Pythons stay
# visible so a job picks the kind of Python CI's uv uses, not whatever else is on
# PATH (E-108).
#
# `${{ github.event.pull_request.base.sha }}` becomes `git merge-base <base> HEAD`;
# <base> defaults to origin/main.
#
# Prints `ci-local: <job> pass|fail` per job; exits 0 only if every job passed.
#
# Narrow mode (--narrow or CI_LOCAL_NARROW=1), opt-in: the test-integration job runs only the
# tests/prd files scripts/ci_local_narrow.py chooses from the branch's changes against <base> (the
# areas it touches plus the site-docs tests, or all of tests/prd when it touches a shared file), and
# its line reads `pass (narrowed)` or `fail (narrowed)`. Every other job runs unchanged. The PR's CI
# still runs the whole suite.
#
# Environment:
#   CI_LOCAL_WORKFLOW  path of the workflow file (default .github/workflows/prd-toolkit.yml)
#   CI_LOCAL_JOBS      space-separated subset of job names to run (default: all)
#   CI_LOCAL_NARROW    1 for narrow mode, as --narrow
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")" && git rev-parse --show-toplevel)
cd "$root"

narrow=${CI_LOCAL_NARROW:-}
if [ "${1:-}" = "--narrow" ]; then narrow=1; shift; fi
base=${1:-origin/main}
workflow=${CI_LOCAL_WORKFLOW:-$root/.github/workflows/prd-toolkit.yml}
base_sha=$(git merge-base "$base" HEAD)

real_home=$HOME
uv_cache=${UV_CACHE_DIR:-$real_home/.cache/uv}
uv_python=${UV_PYTHON_INSTALL_DIR:-$real_home/.local/share/uv/python}
npm_cache=${npm_config_cache:-$real_home/.npm}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/jobs"

# Narrow mode: the test-integration files to run in place of tests/prd, one a line.
narrow_files=
narrowed=
if [ "$narrow" = 1 ]; then
  narrow_files=$work/narrow
  uv run --quiet --no-project python -I "$root/scripts/ci_local_narrow.py" "$base_sha" > "$narrow_files" 2> "$work/narrow.why" \
    || { cat "$work/narrow.why" >&2; echo "ci-local: narrow mode could not choose files" >&2; exit 2; }
  echo "ci-local: test-integration $(cat "$work/narrow.why")"
  sed 's/^/ci-local:   /' "$narrow_files"
  if [ "$(cat "$narrow_files")" != tests/prd ]; then narrowed=" (narrowed)"; fi
fi

# One <job>.sh per job, in workflow order; stdout lists the job names.
BASE_SHA=$base_sha OUT_DIR=$work/jobs WORKFLOW=$workflow JOBS=${CI_LOCAL_JOBS:-} NARROW_FILES=$narrow_files \
  uv run --quiet --with pyyaml python -I -c '
import os, yaml
doc = yaml.safe_load(open(os.environ["WORKFLOW"], encoding="utf-8"))
want = os.environ["JOBS"].split()
unknown = [j for j in want if j not in doc["jobs"]]
if unknown:
    raise SystemExit("ci-local: unknown job(s): " + " ".join(unknown))
BAD = {"env", "if", "working-directory", "shell", "needs", "strategy", "services", "container"}
SUB = "${{ github.event.pull_request.base.sha }}"
def unsupported(msg):
    import sys
    sys.stderr.write("ci-local: unsupported " + msg + "\n")
    sys.exit(2)
if "env" in doc:
    unsupported("top-level key env")
chosen = []
for name, job in doc["jobs"].items():
    for k in job:
        if k in BAD:
            unsupported("job key " + k + " in " + name)
    runs = []
    for s in job.get("steps", []):
        for k in s:
            if k in BAD:
                unsupported("step key " + k + " in " + name)
        if "run" in s:
            runs.append(s["run"])
    text = "\n".join(runs).replace(SUB, os.environ["BASE_SHA"])
    if "${{" in text:
        unsupported("expression ${{ in " + name)
    if name == "test-integration" and os.environ["NARROW_FILES"]:
        files = open(os.environ["NARROW_FILES"], encoding="utf-8").read().split()
        if files != ["tests/prd"]:
            import re, shlex
            text, n = re.subn(r"(pytest\b[^\n]*?) tests/prd$", lambda m: m.group(1) + " " + shlex.join(files), text, flags=re.M)
            if n != 1:
                unsupported("test-integration step for narrow mode: no one pytest line ends in tests/prd")
    chosen.append((name, text))
for name, text in chosen:
    if want and name not in want:
        continue
    with open(os.path.join(os.environ["OUT_DIR"], name + ".sh"), "w", encoding="utf-8") as f:
        f.write("set -e\n" + text + "\n")
    print(name)
' > "$work/names"

results=()
failed=0
while IFS= read -r job; do
  echo "ci-local: $job running"
  home=$(mktemp -d "$work/home.XXXXXX")
  note=
  if [ "$job" = test-integration ]; then note=$narrowed; fi
  if env -i HOME="$home" PATH="$PATH" TMPDIR="${TMPDIR:-/tmp}" LANG="${LANG:-en_US.UTF-8}" \
       UV_CACHE_DIR="$uv_cache" UV_PYTHON_INSTALL_DIR="$uv_python" npm_config_cache="$npm_cache" \
       bash "$work/jobs/$job.sh" </dev/null; then
    results+=("ci-local: $job pass$note")
  else
    results+=("ci-local: $job fail$note")
    failed=1
  fi
done < "$work/names"

if [ "${#results[@]}" -gt 0 ]; then printf '%s\n' "${results[@]}"; fi
exit "$failed"
