"""The stacks rule: the stacks folder, format 3, the Main stack line and every stack file (FR-569 to FR-574, FR-582,
FR-583, FR-601), the Variants table of operations.md (FR-578), and the test cases of a PRD that has stacks (FR-585, FR-586)."""
from .. import stacks
from ..findings import Finding
from ..model import Prd
from ..registry import rule
from .structure import _fm_line

RULE = stacks.RULE


@rule(RULE, description="Checks the stacks of a PRD: a stacks/ folder goes with format: 3 in the frontmatter and one '- Main stack: <stack>' line in section 1; the Main stack line and the stack part of a Target: line each name a stack that has a file stacks/<stack>.md; and each stack file has the heading '# Stack: <stack>', a Profile section with a '- Language: <text>' line, and well-formed Deliverables, Areas, Components and Built tables. Correct the line, the file name, the section or the table row the message names.")
def stacks_rule(prd: Prd):
    """The findings of FR-569 and FR-570 on prd.md and the features files, then those of the entries of stacks/, then
    those of the Variants table, then those of the test cases."""
    here = lambda line, message: Finding("prd.md", line, RULE, message)  # noqa: E731
    folder = stacks.has_folder(prd)
    is_3 = prd.frontmatter.get("format") == "3"
    lines = prd.main_stack_lines
    if folder and not is_3:  # AC-569.1
        yield here(_fm_line(prd, "format"), "stacks/ needs format: 3 in the frontmatter")
    if is_3 and not folder:  # AC-569.2
        yield here(_fm_line(prd, "format"), "format: 3 needs a stacks/ folder that holds a file stacks/<stack>.md for each stack")
    if folder and not lines:  # AC-569.3
        s1 = next((s for s in prd.sections if s.number == 1), None)
        yield here(s1.line if s1 else 1, "stacks/ needs a '- Main stack: <stack>' line in section 1")
    configured = set(stacks.configured(prd))
    if lines:
        line, text = lines[0]
        if not folder:  # AC-569.4
            yield here(line, "Main stack: needs a stacks/ folder")
        if not stacks.is_name(text):  # AC-569.5
            yield here(line, f"Main stack: must be a stack name: {stacks.NAME_FORM}")
        elif folder and text not in configured:  # AC-570.2
            yield here(line, f"stack {text} has no file stacks/{text}.md")
        for later, _ in lines[1:]:  # AC-569.6
            yield here(later, f"Main stack: repeated (first at line {line}); one Main stack: line per PRD")
    for target in prd.targets.values():
        if target.stack and target.stack not in configured:  # AC-570.2
            yield Finding(target.file, target.line, RULE, f"stack {target.stack} has no file stacks/{target.stack}.md")
    for entry in stacks.entries(prd):
        if stacks.stack_of(prd, entry) is None:  # AC-571.1
            yield Finding(f"{stacks.DIR}/{entry}", 0, RULE,
                          f"'{entry}' is not a stack file; a stack file is stacks/<stack>.md, <stack> {stacks.NAME_FORM}")
    found, findings = stacks.load(prd)
    yield from findings
    yield from stacks.read_variants(prd, found)[1]  # FR-578: the Variants table of operations.md
    yield from stacks.case_findings(prd, found)  # FR-585: the stacks key of a test case
    yield from stacks.level_findings(prd, found)  # FR-586: the test cases that apply to a stack with levels
