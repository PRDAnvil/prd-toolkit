"""AC-305.13: prd-format.md gives the Variants table and a requirement's digest and status in a stack."""
from prd_grammar_support import REF, holds_flat


def test_prd_format_holds_the_variants_and_digest_texts():
    """@prd T-305.13"""
    holds_flat(
        REF("prd-format.md"),
        [
            "## Variants",
            "| Variant | Stack | Deliverables | Needs |",
            "A variant is releasable when no requirement blocks it",
            "The Digest cell holds the digest of the requirement",
            "is behind in that stack and reads `approved` there",
        ],
    )
