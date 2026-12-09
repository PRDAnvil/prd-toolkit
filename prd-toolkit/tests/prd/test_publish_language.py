"""The page chrome follows the PRD's language (FR-485)."""

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    COPY, P_REL, REPLACE, S0, BU, HEAD, OV, TE, assert_exit, assert_stderr_single_line_starts, assert_stdout, built,
    holds, holds_not, page, run, steps, sub, tmp,
)


@steps(S0, REPLACE(P_REL + "/prd.md", "updated: 2026-10-29", "updated: 2026-10-29\nlanguage: es"))
def test_publish_language_es(built):
    """@prd T-485.1"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 0)
    assert_stdout(r, sub(tmp, "wrote <tmp>/page.html\n"))
    assert_stderr_single_line_starts(r, "prd_publish: diagram at prd.md:46 shown as source: ")
    text = page(tmp / "page.html")
    assert text.startswith("<!doctype html>\n<html lang=\"es\">"), f"PAGE starts {text[:40]!r}"
    holds(text, "<title>orders PRD 1.0.0</title>", "PAGE")
    for label in ('<label for="tab-overview">Resumen general</label>', '<label for="tab-business">Negocio</label>',
                  '<label for="tab-technical">Técnico</label>'):
        holds(text, label, "PAGE")
    head = HEAD(text)
    holds(head, "<dt>Versión del PRD</dt>", "HEAD")
    holds(head, "<dd>sin commit</dd>", "HEAD")
    ov = OV(text)
    holds(ov, "Responsable: Sample Owner", "OV")
    holds(ov, "Una instantánea del PRD en la versión 1.0.0. El PRD del repositorio es la autoridad.", "OV")
    bu = BU(text)
    holds(bu, "<h2>Supuestos abiertos</h2>", "BU")
    holds(bu, '<h3 id="FR-002">FR-002 Get an order ', "BU")
    holds(TE(text), "<h2>Matriz de requisitos y pruebas</h2>", "TE")
    for t in (">Business<", "no commit", "Open assumptions"):
        holds_not(text, t, "PAGE")


@steps(S0, COPY("fr"), REPLACE("fr/" + P_REL + "/prd.md", "updated: 2026-10-29", "updated: 2026-10-29\nlanguage: fr"))
def test_publish_language_fallback_en(built):
    """@prd T-485.2"""
    tmp = built
    for cmd in ("RENDER", "PUBLISH render fr/docs/prd/orders --out <tmp>/fr.html"):
        assert_exit(run(tmp, cmd), 0)
    for name in ("page.html", "fr.html"):
        text = page(tmp / name)
        assert text.startswith("<!doctype html>\n<html lang=\"en\">"), f"{name} starts {text[:40]!r}"
        holds(text, '<label for="tab-business">Business</label>', name)
        holds(text, "<h2>Open assumptions</h2>", name)
