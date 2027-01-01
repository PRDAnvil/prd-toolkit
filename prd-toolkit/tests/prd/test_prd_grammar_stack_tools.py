"""prd-format.md on a stack's checked tools and its settings (docs/prd/prd-toolkit/test-cases/prd-grammar.yaml)."""
from prd_grammar_support import REF, holds_flat, lacks_flat


def test_format_states_checked_tools_and_settings():
    """@prd T-305.21"""
    text = REF("prd-format.md")
    holds_flat(text, [
        "- Tools: `go version` 1.27 or later, `gofmt`",
        "A code span of two or more words with `<version> or later` after it has its version checked: "
        "`prd stacks tools` runs the span and reports a version that is lower or that it cannot read",
        "`` `go` 1.27 or later `` checks that `go` is there and reads no version",
        "A Profile line with any other key is a **setting**, a value the stack's code must hold, such as "
        "``- Module path: `example/hello`, in `go/go.mod` ``",
    ])
    lacks_flat(text, ["- Tools: `go` 1.27 or later"])
