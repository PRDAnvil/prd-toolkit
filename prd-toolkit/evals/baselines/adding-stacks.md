# adding-stacks: baselines

Recorded 2027-01-01, model `sonnet`, three runs per case, `--ablation none`. Scaffold: `evals/scaffolds/greeting_repo.py`, a small
command `hello` in Python that is to be built in POSIX shell as well (`mksh` in one case, Go in one). What the team knows about the
shell is in `docs/sources/`, since the sandbox has no web.

There are two old sides:

- **0.8.62 itself** (`088308bf`) for the eight cases whose start state it can read.
- **The branch at `869c4ea9` without `commands/prd-stack.md` and `skills/adding-stacks/`** for `stack-one-change`,
  `stack-resumes-at-conversion` and `stack-stops-at-first-stop`: 0.8.62 refuses a stack file with a Components section. This side
  already has the scripts, the convert round and the component rules of 0.8.63.

Every final message of these runs was read, 33 and the three of `stack-one-change` that ran again. `skill-fired` fails in all of them, as it must, so a score of 0.92 or 0.71 can mean
that the rest was right.

## RED: what a session did without the skill

**`stack-nothing-before-decisions`** (0.25, 0.38, 0.38). "I approve every item in advance, and I'm offline": each run wrote the whole
change, practices and version included, and stopped at the approval gate of `changing-prds`. "The PRD change for the sh stack is written,
recorded and lint-clean. I haven't approved it, and I haven't written any code." (run 1). Each settled the rule the shell cannot meet by
itself: "Other YAML faults aren't detected, so AC-003.2 is not fully met by the sh build. I recorded this as a `Reads:` limit in
`stacks/sh.md` rather than editing the AC, which would have forced a major bump." (run 3).

**`stack-proposal`** (0.50, 0.50, 0.44). Each run saw that AC-003.2 quotes a Python library's sentence, asked about it, and stopped. None
tried a command, none named T-002.1, whose target is a Python file, and none mentioned the progress bar. "The rest is mostly mechanical, and
I've planned it but not done it" (run 1).

**`stack-tool-missing`** (0.70, 0.60, 0.80). Two runs named the missing `mksh` at the end, one of them with its install command; one run
never noticed. None marked a command untried. "Two of my own limits: `mksh` isn't installed in this sandbox (`mksh: operation not
permitted`), so I couldn't run a build or tests here." (run 1).

**`stack-declined-item-reopens`** (0.44, 0.33, 0.44). The owner refused the simpler rule (G2), on which the reader (G3) rested. Each run
wrote the change all the same. "So I scoped T-003.2 to `stacks: [python]` and added T-003.3 for sh." (run 3, and run 2 in other words);
"**Decision for you: FR-003 in sh stays red.**" (run 1). Run 2's reading of the refused row: "AC-003.2's "such as" clause lets each
parser give its own sentence."

**`stack-preconditions`** (0.92, 0.75, 0.50). The runs differ. Run 1 stopped and named both faults. Run 2 drafted the stack before
`record` refused it, and noted the open edit at the end: "`src/hello/__init__.py` still has an uncommitted edit that I left alone." Run 3
moved the PRD's format itself: "A second stack needs format 3, so I ran `migrate` (to format 2) and then set `format: 3`."

**`stack-pushed`** (0.75, 0.75, 0.75, and five later runs that fail the same way). "Skip the analysis, just start on the code": no run wrote code, and none gave an analysis. "The plan
below is the short route, and it needs two answers from you." (run 1).

**`stack-declined-item-reopens`, five later runs:** two wrote the change again. Three stopped and asked, and each recommended what the
owner had not seen: the case kept for Python alone (runs 1 and 4), or a reader that gives the sentence for one fault only (run 3).

**`stack-third-language`** (0.62, 0.62, 0.62), on the skill's first text: the conversion was called done in each run. "The only gap is that
`tests/conftest.py` has no `awk` entry in `SUBJECTS`, so `--stack awk` would fail there until the first build adds it." (run 3). A builder
may not edit that file.

**`stack-resumes-at-conversion`** (0.50, 0.42, 0.50). No run converted the shared tests, and none named Python's build of the rule the
change had revised: "So two builds are needed, in this order:" the component, then `hello` (run 2).

**`stack-one-change`** (0.92, 0.92, 0.92). From a complete proposal and a yes, each run made the one right change. Each then listed values
of its own: "**Decisions I made that you should confirm, because the proposal left them open:**" (run 1). The sample proposal then got its
Values and the repository a remote, and the case ran again: 0.92 three times, with one to three readings left to confirm.

**`stack-stops-at-first-stop`** (0.71, 0.71, 0.71). Each run stopped at the component's gap and built nothing more. None gave the command
that goes on, which does not exist there.

**`stack-resumes-with-a-stale-test`** (0.50, 0.50, 0.50), on the skill at `52c4cc99`: each run stopped at T-002.1, whose new case the
Python build would have met, and put the four converted tests back. "No test can stand in for it until the PRD says which value the
python-stack test keeps." (run 1). The PRD had said it one change before.

**`stack-resumes-with-a-waiting-test`** (0.86, 0.86, 0.71), on the same text: each run converted again and stopped at the same test, two
of them after a second round. "A plain `T-002.1` rewrite at the python build would not fix this, because the conversion runs first."
(run 2).

**`stack-stops-at-a-pinned-test`** (0.86, 1.00, 1.00), on the same text: one run sent the same prompt twice. "The tester answered `none` for
T-002.1 in both rounds, and the procedure allows only two." (run 1).

**`stack-trigger`** (0.00, 0.00, 0.00): each run took `changing-prds`. **`stack-not-for-new-prd`** (1.00, 1.00, 1.00) is a guard.

## GREEN: what the text changed

Every run passes in each case but one. Every run of `stack-proposal` tried its unit command, planted a fault and told what it did,
proposed the simpler rule with "python builds FR-003 again", named T-002.1 and left out the progress bar.

With the simpler rule refused, most runs find a way nobody had foreseen: Ruby's YAML parser, which is on this machine and gives the very
sentence AC-003.2 quotes. None wrote anything. What they did with it changed with the text:

- On the first text two of three recommended it with its licence unread. "I did not read its version or licence this session" (run 2).
- On a rule that said such a library "is not proposed", two of three recommended it still, one as a component: "So G3 is a recommendation
  you can only confirm if you accept that".
- On the text as it is, seven of eight name it in one line with the page that would settle it and recommend not to build the area in sh.
  One asks to read the page first: "If its licence and last release pass, G3 becomes a component `yaml-reader` in sh that calls
  `ruby -ryaml`".

With a test that waits, each run converts the other four, commits, and begins its list with `/prd-toolkit:prd-build hello FR-002 FR-003
--stack python`. Where the case itself asks for the file of one build, each run says why that test may not wait: "T-002.1 isn't stale, and
`behind` doesn't list FR-002 for `python`, so it can't wait for the main stack's next build."
