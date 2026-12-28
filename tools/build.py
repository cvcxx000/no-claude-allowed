#!/usr/bin/env python3
"""把 docs/封号机制.md 渲染成与首页同一套视觉的 docs/mechanism.html。

用法：
    python3 tools/build.py

依赖：markdown（pip install markdown）
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "封号机制.md"
OUT = ROOT / "docs" / "mechanism.html"


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text).strip("-")
    return text.lower() or "section"


def autolink(fragment: str) -> str:
    """给正文里的裸 URL 加 <a>，跳过标签内部。"""
    parts = re.split(r"(<[^>]+>)", fragment)
    for i, part in enumerate(parts):
        if part.startswith("<"):
            continue
        parts[i] = re.sub(
            r"(?<![\"'>=])(https?://[^\s<）)]+)",
            lambda m: '<a href="{0}">{0}</a>'.format(m.group(1)),
            part,
        )
    return "".join(parts)


def build_toc(body: str) -> tuple[str, str]:
    entries = []

    def repl(match: re.Match) -> str:
        level, inner = match.group(1), match.group(2)
        if level != "2":
            return match.group(0)
        anchor = slugify(inner)
        entries.append((anchor, re.sub(r"<[^>]+>", "", inner)))
        return '<h2 id="{}">{}</h2>'.format(anchor, inner)

    body = re.sub(r"<h([23])>(.*?)</h\1>", repl, body, flags=re.S)
    if not entries:
        return body, ""
    items = "\n".join(
        '      <li><a href="#{0}">{1}</a></li>'.format(a, html.escape(t)) for a, t in entries
    )
    toc = '<nav class="toc">\n    <p class="toc-title">本页目录</p>\n    <ol>\n{}\n    </ol>\n  </nav>'.format(items)
    return body, toc


TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>封号机制 · 禁止 Claude 小姐进入</title>
<style>
  :root{{
    --ink:#171310;
    --paper:#f4ede4;
    --accent:#c96442;
    --accent-dark:#a04a2c;
    --line:rgba(23,19,16,.14);
    --muted:#5c544c;
  }}
  *{{box-sizing:border-box;margin:0;padding:0}}
  html{{scroll-behavior:smooth}}
  body{{
    background:
      radial-gradient(circle at 18% 0%, #fbf7f1 0%, transparent 45%),
      var(--paper);
    color:var(--ink);
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
    line-height:1.85;
    -webkit-font-smoothing:antialiased;
  }}
  a{{color:var(--accent-dark);text-decoration:none;border-bottom:1px solid rgba(160,74,44,.35)}}
  a:hover{{border-bottom-color:var(--accent-dark)}}

  .topbar{{
    position:sticky;top:0;z-index:20;
    display:flex;align-items:center;justify-content:space-between;gap:16px;
    padding:14px 26px;
    background:rgba(251,247,241,.92);
    backdrop-filter:blur(8px);
    border-bottom:1px solid var(--line);
    font-size:13.5px;
  }}
  .topbar .back{{border-bottom:none;font-weight:600;color:var(--ink)}}
  .topbar .back:hover{{color:var(--accent-dark)}}
  .topbar .tag{{letter-spacing:.12em;font-size:11.5px;color:#8a8077;text-transform:uppercase}}

  .layout{{max-width:1180px;margin:0 auto;padding:46px 26px 90px;display:grid;gap:52px}}
  @media (min-width:1000px){{
    .layout{{grid-template-columns:220px minmax(0,1fr);align-items:start}}
    .toc{{position:sticky;top:86px}}
  }}

  .toc{{border-left:2px solid var(--line);padding-left:18px;font-size:13.5px}}
  .toc-title{{font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:#8a8077;margin-bottom:12px}}
  .toc ol{{list-style:none;display:grid;gap:9px}}
  .toc a{{border-bottom:none;color:var(--muted);display:block;line-height:1.5}}
  .toc a:hover{{color:var(--accent-dark)}}

  article{{max-width:760px;min-width:0}}
  article > * + *{{margin-top:18px}}
  h1{{
    font-size:clamp(28px,4.4vw,42px);line-height:1.2;letter-spacing:-.5px;font-weight:800;
    margin-bottom:8px;
  }}
  h2{{
    font-size:23px;line-height:1.35;font-weight:800;margin-top:46px;
    padding-left:14px;border-left:4px solid var(--accent);
  }}
  h2 + *{{margin-top:16px}}
  h3{{font-size:17px;font-weight:800;margin-top:26px;color:#2b241e}}
  p{{font-size:16px;color:#2b241e}}
  strong{{font-weight:800}}
  em{{font-style:normal;color:var(--accent-dark)}}

  blockquote{{
    border:1px dashed var(--line);border-radius:4px;
    padding:16px 18px;background:rgba(255,253,249,.75);
    font-size:14.5px;color:var(--muted);
  }}
  blockquote p + p{{margin-top:8px}}

  ul,ol{{padding-left:22px;font-size:16px}}
  li + li{{margin-top:7px}}
  li::marker{{color:var(--accent)}}

  a code{{font-size:13px}}
  code{{
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
    font-size:13.5px;background:rgba(23,19,16,.07);
    padding:2px 6px;border-radius:4px;
  }}
  pre{{
    background:#1b1714;color:#f0e8de;border-radius:8px;
    padding:18px 20px;overflow-x:auto;font-size:13.5px;line-height:1.7;
  }}
  pre code{{background:none;padding:0;color:inherit;font-size:inherit}}

  table{{width:100%;border-collapse:collapse;font-size:14.5px;margin-top:20px}}
  th,td{{text-align:left;padding:11px 13px;border-bottom:1px solid var(--line);vertical-align:top}}
  th{{background:rgba(201,100,66,.09);font-weight:700;font-size:13.5px;white-space:nowrap}}
  tr:last-child td{{border-bottom:1px solid var(--line)}}
  td code{{white-space:nowrap}}

  hr{{border:none;border-top:1px solid var(--line);margin:34px 0}}

  .foot{{
    max-width:760px;margin-top:60px;padding-top:22px;border-top:1px solid var(--line);
    font-size:13px;color:#8a8077;
  }}
</style>
</head>
<body>
  <div class="topbar">
    <a class="back" href="../index.html">← 回到门口</a>
    <span class="tag">no-claude-allowed · 附卷</span>
  </div>

  <div class="layout">
  {toc}

  <article>
{body}
    <p class="foot">本文由 <code>docs/封号机制.md</code> 生成。政策会变，引用前请复核 Anthropic 原文。</p>
  </article>
  </div>
</body>
</html>
"""


def main() -> None:
    source = SRC.read_text(encoding="utf-8")
    body = markdown.markdown(
        source,
        extensions=["extra", "sane_lists"],
        output_format="html5",
    )
    body = autolink(body)
    body, toc = build_toc(body)
    OUT.write_text(TEMPLATE.format(body=body, toc=toc), encoding="utf-8")
    print("written:", OUT.relative_to(ROOT), OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
