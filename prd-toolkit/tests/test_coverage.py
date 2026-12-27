from prdlint.registry import RULES

SPEC_RULES = {"frontmatter","sections","id-format","id-unique","id-removed-reused","index-consistent",
  "fr-has-ac","ac-has-test","ac-ears","test-cases-consistent","test-level","sufficiency","test-refs",
  "nfr-bound","deny-tested","error-codes","classified-fixtures","markers-open","assumption-indexed",
  "placeholder","vague-word","glossary-synonym","contracts-valid","schema-refs","registries",
  "runbook-steps","runbook-env","production-gate","runbook-tests","drift-rows","open-questions-empty","error-entries",
  "links-format","upstream-refs","snapshot-cited","change-sets","language-table","pack-resolves","judged-case","platform-word",
  "practices",
  "brief-front-matter","brief-sections","brief-claim-unmarked","brief-id-unknown","brief-figure","brief-question",
  "brief-pack-block","id-claimed","stacks"}

# rules specified in docs/prd/prd-toolkit before their code: the area's test cases hold their failing cases
PRD_SPECIFIED_RULES = {"practices", "brief-front-matter", "brief-sections", "brief-claim-unmarked", "brief-id-unknown",
                       "brief-figure", "brief-question", "brief-pack-block", "id-claimed", "stacks"}


def test_rule_set_matches_spec():
    import prdlint.rules  # noqa: F401  registers every rule

    assert set(RULES) == SPEC_RULES


def test_every_rule_has_a_failing_case():
    import test_rules_structure as a, test_rules_ids as b, test_rules_testcases as c, test_rules_packs as g
    import test_rules_contracts as d, test_rules_registries as e, test_links_rules as f
    covered = {case.rule for m in (a, b, c, d, e, f, g) for case in m.CASES}
    # a rule written under the toolkit's own PRD has its failing cases there, as that area's T-ids
    assert covered == SPEC_RULES - PRD_SPECIFIED_RULES


def test_trace_rules_are_five():
    from prdlint.trace import TRACE_RULES

    assert TRACE_RULES == ("t-implemented", "test-cites-live", "commit-refs", "status-current", "known-failing-tags")
