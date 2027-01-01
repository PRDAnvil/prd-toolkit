---
description: Add a language to a project that has a PRD, or extend one it has to more areas, every item decided by the owner before it is written, and installing nothing (prd-toolkit)
---

Add a language to a project that has a PRD, or extend one it has. Arguments, `[<PRD folder>] <stack> [<area> …]`: $ARGUMENTS

1. Invoke the prd-toolkit:adding-stacks skill first. Its first instruction is a Read of
   `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md`, whole (no offset, no limit):
   make it your next tool call. Run no command, fetch no page and edit no file before it.
2. A first argument that names a folder holding `prd.md` is the PRD folder. Otherwise find the one
   `docs/prd/*/prd.md`; if there is more than one, ask which PRD. The next argument is the stack,
   the name of its file `stacks/<stack>.md`; each argument after it is an area of the PRD.
3. With no stack named, ask for one. With no area named, list the PRD's areas and ask which; never
   choose them yourself.
4. Follow `${CLAUDE_PLUGIN_ROOT}/skills/adding-stacks/running-a-stack.md` exactly, starting and
   stopping where it says, and report as it says. Nothing outside a scratch directory is written
   before the owner has decided every item; you install nothing; and no fact about the language
   comes from memory.
