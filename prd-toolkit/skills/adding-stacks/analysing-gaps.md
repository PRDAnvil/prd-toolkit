# Analysing gaps

Step 2 of `running-a-stack.md`. For each named area: what its requirements need from the language, and an answer for each need,
found in this order. It gives two of the proposal's four tables, **Gaps** and **Wording**, and writes nothing to the PRD.

## 1. List the needs

A **need** is something a requirement relies on that the language must supply: reading YAML, parsing arguments, sending mail.

- **They come from the PRD.** Read the area's requirements, its contracts and its test cases (the area's `prd context` pack, and
  `test-cases/<area>.yaml`). Name each need by what it does, with the ACs that ask for it.
- **The main stack's code shows what supplies a need today.** Read its imports and its `Libraries:` line as evidence: a library that
  serves an AC points to a need you may have missed. The code never defines behaviour. What it does beyond the PRD is no need.
- **What no requirement depends on is left out** (a progress bar, a colour, a debug option): it gets no row in any table. One line
  after the tables names it: `Left out, no requirement depends on it: <what> (<its library>).` So each library the main stack imports
  ends in one of two places, a row or that line.

One row per need. A need that two areas share is one row that names both.

## 2. Answer each need: four questions, in this order

Stop at the first that answers it. The order matters: a library found first hides a rule that asked for too much.

1. **Does the PRD ask for more than it means to?** A rule or a test case that pins what the old language happens to do (a parser's
   own sentence, how it reads `yes`, the order of a hash, a number's last digit) costs every other language an imitation. Propose a
   **simpler rule**: the AC in new words, whole, saying what its user needs (the file and the line, and not the parser's phrase). It
   is a row of its own, with the cost `<main stack> builds <FR-nnn> again`. Then answer what is left of the need with questions 2
   to 4, in a second row that rests on the first. What the new words leave open (the key is not there, or there twice; a text in
   quotes) goes to the proposal's **Values**, each with your recommendation.
2. **Does the language's own library cover it?** → `standard`, and Where names the part of it.
3. **Is there a library that does?** → `library`, and Where names it with its version. Judge it from its own documentation and
   repository, read in this session: its licence, its last release, and whether it meets the requirement **as written**, each of
   the AC's cases. One that fails on any of the three is not proposed: the row says what was read and why not. Another language's
   library that this stack would call is judged the same, and so is one that would do a component's work.
   **Read its licence and its last release before you write the row,** on its own page or in the files it ships with on this
   machine. While one of them is unread, the library stands in one line under the table and nowhere else, however well your trial
   of it went: `Not proposed: <library>, its <licence or last release> is unread; <the page that would say it>`. The owner can then
   name or open that page. Go on to question 4.
4. **Otherwise** → `component`, an area of this PRD that supplies it with code of its own.

**When none of the four answers it, the Answer is `none`.** The row says why, and what you recommend is one of two things: a simpler
rule (also one the owner has refused, now with what the refusal costs), or not to build this area in this language. A library you
would read later is neither ("if its licence is fine"): its one line names the page, and the owner may ask for it.

**Try the answer** on an example the PRD gives for the need, a test case's input and expected output, in a throwaway file under
`<scratch>`, when the tools are there. The row's Checked cell says `tried` or `read about`. A library is tried only when it is on
this machine already: you install none.

**A need met in part is not met.** An answer that gives the expected result for the one test case and not for the rule behind it
goes back to question 1, or to the next one. It is never written down as a limit of the new build.

## 3. A component

Each is a new area, born in this stack. Draft for the proposal:

- **Its requirements, and no more than its users need.** A reader of `<key>: <text>` lines, when that is what the ACs ask for, and
  not all of YAML. What the area that calls it does not use is not in it.
- **Its interface,** in the stack's own language: the name of each function, what it takes, what it returns, and each error. Other
  areas' code calls this and nothing else, so a caller must be able to meet its own ACs through it: go through them one by one. One
  that needs the number of a line needs an interface that gives it.
- **The command that drives it,** for the black-box tests: it takes a file or arguments, goes through that interface, prints what
  came back and exits with a stated code. It is built for the tests and is no deliverable. The stack's `Subject` line names it.
- **Every value stated:** exit codes, messages, the stream each goes to, a file that is not there, a key that is there twice. One the
  PRD does not give is a line of the proposal's **Values**. Its builder asks about each one left out, and the build stops.
- **Its test cases:** the command's at a shared level, the interface's at `unit`.
- **Its Boundary:** its own files, and each file it shares with the stack's other areas, which their rows name too. In a PRD that
  has an `adoption.md`, that is the area's row there; otherwise its row in the stack's Areas table.

An area of this PRD that already supplies the need in the main stack is the component: it gains a row in the new stack's Areas table,
and no second area is made.

## 4. The wording check

A shared test case is run against both builds, so it may speak of neither. Read every test case of the named areas, its `target`,
`preconditions`, `input` and `expect`, and the Harness. List each that

- names a file, a module or a function of one build (`target: code:src/<name>/__main__.py`),
- quotes text only one language or its library produces, or
- says how to start the program in one language.

Each is a row of **Wording**, with its fix: name the subject instead (`code:<area>`), take the simpler rule of question 1 (the row then
rests on it), or split it into a shared case for what both builds do and a case with `stacks: [<stack>]` for what one does. A unit
case is not shared: it stays as it is when it names what it calls and the Harness says how each stack calls it. A case that changes
sends its requirement back to `approved`, so the row's cost is the main stack's build of it, with no code to change when only the
words did.

No such case: the table is one line, `Wording: every shared case names the subject.`
