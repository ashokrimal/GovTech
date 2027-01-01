#!/usr/bin/env python3
"""The old page addresses lead on to govtechnepal.com.

    python3 scripts/forward.py OUT_DIR     # writes index.html and district-offices.html there

data/forward.json holds the addresses on the new site. Search words, an office (#o-ID), a level, a province,
a kind of office and the phone list are taken along. Anything else in an old link is dropped, so a link
can never lead to another site. data/ and assets/ next to these pages stay where they are.
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(s, quote=True)

PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nepal Government Directory has moved to govtechnepal.com</title>
<link rel="canonical" href="%(canonical)s">
<meta name="description" content="Phone numbers, websites and contact persons of Nepal government offices, now on govtechnepal.com.">
<meta property="og:title" content="Nepal Government Directory"><meta property="og:url" content="%(canonical)s"><meta property="og:image" content="https://nirajbhusal.github.io/GovTech/directory/assets/share.png">
<meta name="twitter:card" content="summary_large_image">
<script>
(function (l) {
  var M = %(map)s, q = new URLSearchParams(l.search), h = l.hash.slice(1), to = M.main, add = [], m;
  function has(list, v) { return list.indexOf(v) >= 0; }
  var words = (q.get('q') || '').trim().slice(0, 200), level = q.get('level') || '', prov = (q.get('province') || '').toLowerCase();
  if ((m = /^o-([a-z0-9-]+)$/.exec(h))) to = M.office + m[1];
  else if (h === 'poll') to = M.poll;
  else if (has(M.kinds, h)) to = M.kind + h;
  else {
    if (!level && has(M.levels, h)) level = h;
    if ((q.get('view') === 'phones' || h === 'phones') && !q.get('q')) to = M.phones;
    else if (words || level || prov) to = M.list;
    if (words) add.push('q=' + encodeURIComponent(words));
    if (to === M.list) {
      if (has(M.levels, level)) add.push('type=' + level);
      if (has(M.provinces, prov) && !words) add.push('p=' + prov);
    }
  }
  add.push('lang=' + (q.get('lang') === 'ne' ? 'ne' : 'en'));
  var i = to.indexOf('#'), tail = i < 0 ? '' : to.slice(i);
  if (i >= 0) to = to.slice(0, i);
  l.replace(M.site + to + '?' + add.join('&') + tail);
})(location);
</script>
<noscript><meta http-equiv="refresh" content="3; url=%(plain)s"></noscript>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#fff;color:#0B1530;font:18px/1.6 system-ui,sans-serif}main{max-width:32rem;padding:2rem}h1{font-size:1.5rem;line-height:1.3;margin:0 0 .6rem}p{margin:.4rem 0}a{color:#003893}</style>
</head>
<body>
<main>
<h1>The directory has moved to govtechnepal.com</h1>
<p lang="ne">यो निर्देशिका अब govtechnepal.com मा छ।</p>
<p><a href="%(plain)s">Open the directory on govtechnepal.com</a></p>
</main>
</body>
</html>
'''


def main(out):
    with open(os.path.join(HERE, "..", "data", "forward.json"), encoding="utf-8") as f:
        c = json.load(f)
    for k in ("site", "list", "office", "kind", "phones", "poll", "offices"):
        if not c.get(k):
            raise SystemExit("forward.json: no address yet for " + k)
    if c["site"] != "https://govtechnepal.com":
        raise SystemExit("forward.json: site must be https://govtechnepal.com")
    for name, main_page in (("index.html", c["list"]), ("district-offices.html", c["offices"])):
        m = {k: c[k] for k in ("site", "list", "office", "kind", "phones", "poll", "levels", "provinces", "kinds")}
        m["main"] = main_page
        page = PAGE % {"map": json.dumps(m, separators=(",", ":")).replace("<", "\\u003c"), "canonical": E(c["site"] + main_page), "plain": E(c["site"] + main_page + "?lang=en")}
        assert "\u2014" not in page
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(page)
        print("wrote", name, len(page.encode()), "bytes, leads to", c["site"] + main_page)


if __name__ == "__main__":
    main(sys.argv[1])
