#!/usr/bin/env python3
"""요약 사이트(https://chanveler.github.io/summary-notes/) 게시.

  python3 publish.py add <html> <id> "<종류>" "<제목>" "<채널>" <원본URL> [YYYY-MM-DD]
      r/<id>.html 로 복사, items.json 갱신, index.html 재생성, git push.
      → 페이지 URL을 출력.
  python3 publish.py build      # 색인만 재생성
LLM 없이 도는 스크립트라 토큰을 쓰지 않는다.
"""
import os, sys, json, shutil, html, subprocess, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://chanveler.github.io/summary-notes"
ITEMS = os.path.join(BASE, "items.json")


def load():
    return json.load(open(ITEMS, encoding="utf-8")) if os.path.exists(ITEMS) else []


def build(items):
    items = sorted(items, key=lambda x: (x["date"], x["id"]), reverse=True)
    rows = []
    for it in items:
        rows.append(
            f'<li data-k="{html.escape(it["kind"])}"><span class="d">{it["date"][2:]}</span>'
            f'<span class="k">{html.escape(it["kind"])}</span>'
            f'<a href="r/{it["id"]}.html">{html.escape(it["title"])}</a>'
            f'<span class="c">{html.escape(it.get("channel", ""))}</span></li>')
    kinds = sorted({it["kind"] for it in items})
    btns = "".join(f'<button onclick="f(\'{html.escape(k)}\')">{html.escape(k)}</button>' for k in kinds)
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>요약 모음</title>
<style>
body{{font-family:-apple-system,"Apple SD Gothic Neo",sans-serif;background:#f7f5f1;color:#1e1a14;max-width:860px;margin:0 auto;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} p.s{{color:#6b6358;margin:0 0 16px;font-size:14px}}
input{{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #e0dbd2;border-radius:8px;font-size:15px;margin-bottom:10px}}
button{{border:1px solid #e0dbd2;background:#fff;border-radius:14px;padding:4px 12px;margin:0 6px 12px 0;cursor:pointer}}
ul{{list-style:none;padding:0;margin:0}}
li{{background:#fff;border:1px solid #e0dbd2;border-radius:8px;padding:10px 12px;margin-bottom:8px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline}}
.d{{color:#6b6358;font-size:13px;font-variant-numeric:tabular-nums}} .k{{background:#9a6f2e;color:#fff;border-radius:4px;padding:1px 6px;font-size:12px}}
a{{color:#1e1a14;text-decoration:none;font-weight:600;flex:1 1 60%}} a:hover{{color:#2e7a8f}} .c{{color:#6b6358;font-size:13px}}
</style></head><body>
<h1>요약 모음</h1><p class="s">영상·블로그 요약 {len(items)}건 · 최신순</p>
<input id="q" placeholder="제목·채널 검색" oninput="f()">
<div><button onclick="f('')">전체</button>{btns}</div>
<ul id="l">{''.join(rows)}</ul>
<script>let K='';function f(k){{if(k!==undefined)K=k;const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('#l li').forEach(li=>{{li.style.display=(!K||li.dataset.k===K)&&li.textContent.toLowerCase().includes(q)?'':'none'}})}}</script>
</body></html>"""
    open(os.path.join(BASE, "index.html"), "w", encoding="utf-8").write(page)


def push(msg):
    g = lambda *a: subprocess.run(["git", "-C", BASE, *a], capture_output=True, text=True)
    g("add", "-A")
    if g("diff", "--cached", "--quiet").returncode == 0:
        return
    g("commit", "-q", "-m", msg)
    r = g("push", "-q", "-u", "origin", "main")
    if r.returncode:
        raise RuntimeError(r.stderr)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    items = load()
    if a[0] == "add":
        src, vid, kind, title, ch, url = a[1:7]
        date = a[7] if len(a) > 7 else datetime.date.today().isoformat()
        os.makedirs(os.path.join(BASE, "r"), exist_ok=True)
        dst = os.path.join(BASE, "r", f"{vid}.html")
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
        items = [i for i in items if i["id"] != vid]
        items.append({"id": vid, "kind": kind, "title": title, "channel": ch, "url": url, "date": date})
        json.dump(items, open(ITEMS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        build(items)
        push(f"add {vid}")
        print(f"{SITE}/r/{vid}.html")
    elif a[0] == "build":
        build(items)
        push("rebuild")
        print(SITE + "/")


if __name__ == "__main__":
    main()
