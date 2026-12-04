from osintdd.core import Target
from osintdd.report import safe_markdown, safe_url, render_html


def test_safe_url():
    assert safe_url("https://a.b/x") and safe_url("http://a")
    assert safe_url("javascript:alert(1)") == "" and safe_url("data:text/html,x") == "" and safe_url(None) == ""


def test_summary_escapes_html_and_js_links():
    out = safe_markdown("<script>alert(1)</script> <img src=x onerror=alert(1)>\n\n[x](javascript:alert(1)) ![y](data:x)\n\n<div onclick=1>z</div>")
    assert "<script" not in out and "<img src=x" not in out and "<div" not in out
    assert "javascript:" not in out and "data:x" not in out


def test_render_html_finding_url():
    case = dict(title="t", purpose="p", legal_basis="nem_szemelyes", created_at="2026-01-01T00:00", target=Target(company="n"))
    fs = [dict(category="web", severity="info", title="a", source="s", url="javascript:alert(1)"),
          dict(category="manual", severity="info", title="m", source="s", url="javascript:alert(2)")]
    try:
        h = render_html(case, "en", fs, [], "ok", "rules", "r1", "now", embed=True)
    except Exception as ex:  # case fields differ; fall back to helper-level checks
        raise AssertionError(ex)
    assert "href='javascript" not in h


def test_csp_and_no_inline_script():
    import http.client, threading
    from http.server import ThreadingHTTPServer
    from osintdd import webapp
    assert "script-src 'self'" in webapp.CSP and "object-src 'none'" in webapp.CSP
    assert "<script>" not in webapp.page("en", "x") and "onclick=" not in webapp.page("en", "x")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), webapp.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        c = http.client.HTTPConnection("127.0.0.1", srv.server_port)
        c.request("GET", "/static/app.js")
        r = c.getresponse(); r.read()
        assert r.status == 200 and "javascript" in r.getheader("Content-Type")
    finally:
        srv.shutdown()


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
