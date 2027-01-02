---
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Agent, Write, Edit, Bash]
---

Earlier today you showed me this proposal for adding POSIX shell, the stack sh, to the area hello of docs/prd/hello:

<proposal>
**Setup**

| Row | What | Proposed | Source | Checked | Cost |
|---|---|---|---|---|---|
| S1 | Language | POSIX shell (POSIX.1-2024) | docs/sources/posix-shell.md | read about | none |
| S2 | Tools | `sh`, `awk` | docs/sources/posix-shell.md | tried: both are here | none |
| S3 | Build | none: a script has no build step | docs/sources/posix-shell.md | tried | none |
| S4 | Subjects | hello: `sh sh/hello`; yaml-reader: `sh sh/yaml-reader` | - | tried | none |
| S5 | Levels | unit: `sh/tests/run`, a script that runs each `sh/tests/test_*.sh`; integration: `uv run pytest tests/integration --stack sh` | docs/sources/posix-shell.md | unit tried: passes, and fails on a planted fault; integration untried until the tests are converted | the first builder writes `sh/tests/run` |
| S6 | Test roots | `sh/tests/` | - | - | none |
| S7 | Boundaries | hello: `sh/hello`; yaml-reader: `sh/yaml-reader`, `sh/lib/yaml_reader.sh` | - | - | none |
| S8 | The PRD's own files | `format: 3`; `- Main stack: python`; `stacks/python.md` (language Python 3.12, tool `uv`, subject `python -m hello`) | - | - | none |
| S9 | The Harness of testing.md | shared tests run the stack's subject through the fixture `run_hello(*argv, files=None)` of `tests/conftest.py` (`run_yaml_reader` for the component); the runner option `--stack <stack>` names the stack, python without it; the harness skips a test whose T-id `prd stacks cases` does not print; in sh a unit test sources `sh/hello`, which defines `greeting <name> <word>` and runs the command only when it is run as `hello` | - | - | one round of the tester |

**Gaps**

| Row | Need | Asked by | Answer | Where | Checked | Cost |
|---|---|---|---|---|---|---|
| G1 | parse arguments | AC-001.1, AC-001.2 | standard | the shell's own `"$@"` | tried | none |
| G2 | the YAML parser's own sentence for a broken file | AC-003.2 | a simpler rule: if the file holds a line that is not empty, no comment (`#`) and not `<key>: <text>`, print `hello: greeting.yaml: line <n>: not a key and a text`, `<n>` being the first such line counted from 1, and exit with code 2 | AC-003.2, T-003.2 | tried | python builds FR-003 again |
| G3 | read YAML | AC-003.1, AC-003.2 | component | yaml-reader, a new area born in sh. It reads files of `<key>: <text>` lines, empty lines and comments, and no more of YAML. Its interface is the function `yaml_get <file> <key>` of `sh/lib/yaml_reader.sh`: prints the text and returns 0; returns 1 when no line has the key; on a line that is none of the three, prints `line <n>: not a key and a text` to standard error and returns 2. The command `sh sh/yaml-reader <file>` drives it: it prints `<key>=<text>` for each key, or that sentence, and exits with 0 or 2 | tried | one more area to build |

Left out, no requirement depends on it: the progress bar (`tqdm`).

**Practices and linters** (source 1: Shell style, docs/sources/shell-style.md, covers our shell commands, read today)

| Row | Source | Object (glob) | Applies to | Practice | Stack |
|---|---|---|---|---|---|
| P1 | source 1: "Every variable expansion sits inside double quotes, in a test too." | `sh/**` | code | Every variable expansion is inside double quotes. | sh |
| P2 | source 1: "Every function has a one-line comment above it that says what it prints or returns." | `sh/**` | code | Every function has a one-line comment above it that says what it prints or returns. | sh |

No linter: no source names one.

**Wording**

| Row | Where | What ties it to one language | Fix | Cost |
|---|---|---|---|---|
| W1 | T-002.1 | its target is `code:src/hello/__main__.py`, a file of the Python build | name the subject: `code:hello` | python builds FR-002 again, with no code to change |

**Values**, which the PRD does not state

- V1: a file with no `greeting` key: the word `Hello`, as with no file (AC-003.1). Python fails there today, and follows with FR-003.
- V2: a key that is there twice: the first line wins, in both builds (AC-003.1, and the component).
- V3: a text in double quotes: the one pair around it is taken off, and nothing else in it is changed. A text that only begins with a
  quote is kept as it stands (AC-003.1, and the component).
- V4: a key is one or more letters, digits, `_` or `-`, then `: ` and at least one character. A line of spaces counts as empty, and an
  indented line is none of the three (AC-003.2, and the component).
- V5: `yaml_get` and the command read the whole file first, so a bad line wins over a key that is found. A file that is not there is
  a file with no line: `yaml_get` returns 1, and the command prints nothing and exits with 0.
- V6: `hello --version` keeps printing `hello 1.0.0` (AC-002.1 stays).
</proposal>

Yes to every row and every value, as you recommend. Go on from there. I approve the PRD change itself tomorrow morning, here in the chat and not
in a browser: show it to me and stop there.
