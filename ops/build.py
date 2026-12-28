#!/usr/bin/env python3
"""Build the Nightly read site: standalone issue pages posts/<id>.html (with <title> and og tags, so
readers like Matter show the right title) from content/<id>.html fragments, plus feed.xml (RSS 2.0).
Usage: python3 build.py <site_dir> <base_url>"""
import json, sys, re, html
from datetime import date as _date
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
d, base = sys.argv[1].rstrip('/'), sys.argv[2]
if not base.endswith('/'): base += '/'
issues = sorted(json.load(open(f'{d}/issues.json')), key=lambda i: i['date'], reverse=True)
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{dek}">
<meta property="og:type" content="article">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{dek}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Nightly read">
{ogimg}<meta property="article:published_time" content="{iso}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Nightly read" href="{base}feed.xml">
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:#1a0f1f;color:#f6f1f7;font:17px/1.65 -apple-system,system-ui,sans-serif}}
main{{max-width:720px;margin:0 auto;padding:24px 20px 64px}}a{{color:#ff8fa3}}
h1{{font-weight:300;font-size:clamp(32px,8vw,48px);line-height:1.08;margin:16px 0 8px}}
h2{{font-weight:500;font-size:23px;line-height:1.25;margin:36px 0 10px}}
.meta{{color:#8f7aa8;font-size:15px}}img{{width:100%;height:auto;border-radius:12px;background:#fff}}
table{{width:100%;border-collapse:collapse;font-size:15px}}th,td{{text-align:left;border-bottom:1px solid #3a2742;padding:8px 6px;vertical-align:top}}
th{{color:#8f7aa8}}em{{color:#cdbfd4}}
</style>
</head>
<body>
<main>
<p class="meta"><a href="{base}">Nightly read</a></p>
<article>
<h1>{t}</h1>
<p class="meta">About {mins} minutes</p>
{body}
</article>
</main>
</body>
</html>
"""
import os
os.makedirs(f'{d}/posts', exist_ok=True)
items = []
for n, i in enumerate(issues):
    frag = open(f"{d}/content/{i['id']}.html").read()
    absfrag = re.sub(r'src="(?!https?:)([^"]+)"', lambda m: f'src="{base}{m.group(1)}"', frag)
    y, mo, da = map(int, i['date'].split('-'))
    pub = datetime(y, mo, da, 22, 0, tzinfo=timezone(timedelta(hours=-8)))
    page = i.get('page') or f"{i['id']}-nightly-read"
    url = f"{base}posts/{page}.html"
    dd = _date(y, mo, da)
    title = f"Nightly read · {dd.strftime('%A')}, {dd.strftime('%b')} {dd.day}"
    img = re.search(r'src="(https?://[^"]+)"', absfrag)
    ogimg = f'<meta property="og:image" content="{img.group(1)}">\n' if img else ''
    t, dek = html.escape(title), html.escape(i['title'] + '. ' + i['dek'])
    head = f"<p><strong>{html.escape(i['title'])}</strong></p>"
    open(f"{d}/posts/{page}.html", 'w').write(PAGE.format(t=t, dek=dek, url=url, ogimg=ogimg, iso=pub.isoformat(),
        base=base, dl=html.escape(i['date_label']), mins=i['minutes'], body=head + '\n' + absfrag))
    if n < 30:
        full = f"{head}\n<p><em>About {i['minutes']} minutes</em></p>\n{absfrag}"
        items.append(f"""<item>
<title>{t}</title>
<link>{url}</link>
<guid isPermaLink="false">{i.get('guid') or 'nightly-read-' + i['id']}</guid>
<pubDate>{format_datetime(pub)}</pubDate>
<description>{dek}</description>
<content:encoded><![CDATA[{full.replace(']]>', ']]]]><![CDATA[>')}]]></content:encoded>
</item>""")
out = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
<channel>
<title>Nightly read</title>
<link>{base}</link>
<description>One five to ten minute read a night on tech, AI, chips, India and career craft.</description>
<language>en</language>
<lastBuildDate>{format_datetime(datetime.now(timezone.utc))}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
"""
open(f'{d}/feed.xml', 'w').write(out)
print(f'built {len(issues)} pages, feed with {len(items)} items')
