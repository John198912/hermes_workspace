#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
excavate_toolkit.py — 专题深挖前置探查与硬核学术/本地情报联动工具箱 (v3.5)
================================================================================
核心职责：
  1. `init`：一键初始化标准化专题深挖工作目录（含 `sources/` 本地一手文献缓存仓）。
  2. `local-seeds`：毫秒级联动上游 `hotspot-research v3.0` 的四大本地资产池：
     - 当日/近期快讯底表 (`reports/hotspot/hotspot_daily.json`)
     - 7d 名人演讲与播客雷达 (`reports/hotspot/speech_radar_latest.json` & `speeches/*.md`)
     - 跨日连续性线索库 (`reports/hotspot/_week_clues.json`)
     - 本地深度专题研究库 (`research/*.md`)
     自动提取【核心种子】与【跨轨碰撞关联种子】，彻底打通上下游数据孤岛！
  3. `papers`：零 API Key 并发检索 **OpenAlex**（全球同行评议期刊/顶会，含精确引用数与 DOI）
     与 **arXiv**（前沿 AI 预印本），为深度技术与政治经济议题补齐 P1 学术级实证弹药。

用法：
  python3 skills/hotspot-topic-excavator/scripts/excavate_toolkit.py init <topic_slug> [--date 2026-11-18]
  python3 skills/hotspot-topic-excavator/scripts/excavate_toolkit.py local-seeds "verification" "Nadella" "测试"
  python3 skills/hotspot-topic-excavator/scripts/excavate_toolkit.py papers "AI coding verification debt" --limit 6
"""

import argparse
import concurrent.futures
import gzip
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
import warnings
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

warnings.filterwarnings("ignore")
CST = timezone(timedelta(hours=8))


def get_project_root() -> Path:
    if "HOTSPOT_DIR" in os.environ and os.path.exists(os.environ["HOTSPOT_DIR"]):
        return Path(os.environ["HOTSPOT_DIR"]).resolve()
    cwd = Path.cwd().resolve()
    if (cwd / "reports").exists() and (cwd / "config").exists():
        return cwd
    script_dir = Path(__file__).resolve().parent
    for anc in [script_dir.parent, script_dir.parent.parent, script_dir.parent.parent.parent]:
        if (anc / "reports").exists() and (anc / "config").exists():
            return anc
    return cwd


PROJECT_ROOT = get_project_root()


def _http_get(url: str, timeout: int = 12) -> str:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "HotspotTopicExcavator/3.5 (mailto:research@localhost)",
            "Accept-Encoding": "gzip",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        raw = r.read()
        if r.info().get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            try:
                raw = gzip.decompress(raw)
            except Exception:
                pass
        return raw.decode("utf-8", errors="replace")


def cmd_init(slug: str, date_str: str = None) -> int:
    clean_slug = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff]+", "-", slug.strip()).strip("-").lower()
    dt = date_str or datetime.now(CST).strftime("%Y-%m-%d")
    base_dir = PROJECT_ROOT / "reports" / "hotspot-topic-excavator_qoder" / dt / clean_slug
    sources_dir = base_dir / "sources"
    sources_dir.mkdir(parents=True, exist_ok=True)
    print(f"TOPIC_DIR={base_dir}")
    print(f"SOURCES_DIR={sources_dir}")
    print(f"REPORT_PATH={base_dir / 'report.md'}")
    return 0


def cmd_local_seeds(keywords: List[str]) -> int:
    kws = [k.strip().lower() for k in keywords if k.strip()]
    if not kws:
        print("ERROR: 请提供至少 1 个探查关键词", file=sys.stderr)
        return 1

    hotspot_dir = PROJECT_ROOT / "reports" / "hotspot"
    hits = {"daily_pulse": [], "speech_radar": [], "week_clues": [], "local_research": []}

    def _score_match(blob: str) -> int:
        bl = blob.lower()
        return sum(1 for k in kws if k in bl)

    # 1. 扫描最新快讯底表 JSON
    daily_json = hotspot_dir / "hotspot_daily.json"
    if daily_json.exists():
        try:
            data = json.loads(daily_json.read_text(encoding="utf-8"))
            for it in data.get("items", []):
                blob = f"{it.get('title', '')} {it.get('snippet', '')} {it.get('source', '')}"
                sc = _score_match(blob)
                if sc > 0:
                    hits["daily_pulse"].append((sc, it))
        except Exception:
            pass

    # 2. 扫描 7d 名人演讲与思想雷达 JSON + 本地已切片 speeches/*.md
    radar_json = hotspot_dir / "speech_radar_latest.json"
    if radar_json.exists():
        try:
            rdata = json.loads(radar_json.read_text(encoding="utf-8"))
            for it in rdata.get("items", []):
                blob = f"{it.get('title', '')} {it.get('snippet', '')} {' '.join(it.get('matched_thinkers', []))}"
                sc = _score_match(blob)
                if sc > 0:
                    hits["speech_radar"].append((sc, it))
        except Exception:
            pass

    speeches_dir = hotspot_dir / "speeches"
    if speeches_dir.exists():
        for md in sorted(speeches_dir.glob("*.md"), reverse=True)[:45]:
            try:
                txt = md.read_text(encoding="utf-8")[:6000]
                sc = _score_match(txt)
                if sc > 0:
                    first_line = txt.splitlines()[0].lstrip("# ").strip() if txt else md.name
                    if md.name.endswith("_restore.md"):
                        kind_tag = "[本地深度还原精炼版]"
                    elif md.name.endswith("_zh.md"):
                        kind_tag = "[本地中文精译逐字稿]"
                    else:
                        kind_tag = "[本地原文逐字稿]"
                    hits["speech_radar"].append((sc + 1, {"title": f"{kind_tag} {first_line}", "source": str(md), "url": str(md), "published_cst": md.name[:10]}))
            except Exception:
                pass

    # 3. 扫描 _week_clues.json 跨日演化链
    clues_file = hotspot_dir / "_week_clues.json"
    if clues_file.exists():
        try:
            clues = json.loads(clues_file.read_text(encoding="utf-8"))
            for cid, cval in clues.items():
                blob = f"{cval.get('topic', '')} {cval.get('desc', '')}"
                sc = _score_match(blob)
                if sc > 0:
                    hits["week_clues"].append((sc, cid, cval))
        except Exception:
            pass

    # 4. 扫描 research/ 本地深度文献沉淀
    res_dir = PROJECT_ROOT / "research"
    if res_dir.exists():
        for md in res_dir.rglob("*.md"):
            try:
                txt = md.read_text(encoding="utf-8")[:5000]
                sc = _score_match(f"{md.name} {txt}")
                if sc > 0:
                    title = txt.splitlines()[0].lstrip("# ").strip() if txt else md.name
                    hits["local_research"].append((sc, str(md.relative_to(PROJECT_ROOT)), title[:100]))
            except Exception:
                pass

    print(f"=== 🔎 本地情报仓双向种子探查结果 (Keywords: {kws}) ===")

    print(f"\n[1] 24h 快讯底表命中 ({len(hits['daily_pulse'])} 条):")
    for sc, it in sorted(hits["daily_pulse"], key=lambda x: x[0], reverse=True)[:8]:
        print(f"  • ({it.get('published_cst', '')}) [{it.get('source')}] {it.get('title')}")
        print(f"    URL: {it.get('url')} | 摘要: {it.get('snippet', '')[:160]}")

    print(f"\n[2] 7d 名人演讲与长对谈种子命中 ({len(hits['speech_radar'])} 条):")
    for sc, it in sorted(hits["speech_radar"], key=lambda x: x[0], reverse=True)[:8]:
        print(f"  • ({it.get('published_cst', '')}) [{it.get('source')}] {it.get('title')}")
        print(f"    URL/Path: {it.get('url')}")

    print(f"\n[3] 跨日发酵周线索 _week_clues 命中 ({len(hits['week_clues'])} 条):")
    for sc, cid, cval in sorted(hits["week_clues"], key=lambda x: (x[0], x[2].get("days", 0)), reverse=True)[:8]:
        print(f"  • [{cid}] (持续 {cval.get('days', 1)} 天 · 首发 {cval.get('first_seen', '')} · {cval.get('signal', '')}) {cval.get('topic')}")
        print(f"    演化轨迹: {cval.get('desc', '')[:180]}")

    print(f"\n[4] 本地既有深度专题库命中 ({len(hits['local_research'])} 篇):")
    for sc, rel_p, t in sorted(hits["local_research"], key=lambda x: x[0], reverse=True)[:5]:
        print(f"  • `{rel_p}` — {t}")

    return 0


def _reconstruct_openalex_abstract(inv_idx: Dict) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    pos_map = {}
    for word, positions in inv_idx.items():
        for p in positions:
            pos_map[p] = word
    if not pos_map:
        return ""
    words = [pos_map[i] for i in sorted(pos_map.keys())]
    return " ".join(words)[:450]


def _search_openalex(query: str, limit: int = 5) -> List[Dict]:
    q = urllib.parse.quote(query)
    url = f"https://api.openalex.org/works?search={q}&per-page={limit}&sort=relevance_score:desc"
    try:
        data = json.loads(_http_get(url, timeout=12))
        out = []
        for w in data.get("results", []):
            title = w.get("display_name") or w.get("title") or ""
            yr = w.get("publication_year", "")
            cites = w.get("cited_by_count", 0)
            doi = w.get("doi") or w.get("id") or ""
            loc = (w.get("primary_location") or {}).get("source") or {}
            venue = loc.get("display_name", "Scholarly Work")
            authors = [
                (a.get("author") or {}).get("display_name", "")
                for a in (w.get("authorships") or [])[:3]
            ]
            abs_txt = _reconstruct_openalex_abstract(w.get("abstract_inverted_index"))
            out.append({
                "db": "OpenAlex",
                "title": title,
                "year": yr,
                "citations": cites,
                "venue": venue,
                "authors": ", ".join(x for x in authors if x),
                "url": doi,
                "abstract": abs_txt,
            })
        return out
    except Exception:
        return []


def _search_arxiv(query: str, limit: int = 5) -> List[Dict]:
    q = urllib.parse.quote(f"all:{query}")
    url = f"http://export.arxiv.org/api/query?search_query={q}&start=0&max_results={limit}&sortBy=relevance&sortOrder=descending"
    try:
        xml_txt = _http_get(url, timeout=12)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        root = ET.fromstring(xml_txt)
        out = []
        for entry in root.findall("a:entry", ns):
            title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "")).strip()
            pub = (entry.findtext("a:published", "", ns) or "")[:10]
            link = (entry.findtext("a:id", "", ns) or "").strip()
            summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "")).strip()[:450]
            authors = [au.findtext("a:name", "", ns) for au in entry.findall("a:author", ns)[:3]]
            out.append({
                "db": "arXiv",
                "title": title,
                "year": pub,
                "citations": "Preprint",
                "venue": "arXiv",
                "authors": ", ".join(x for x in authors if x),
                "url": link,
                "abstract": summary,
            })
        return out
    except Exception:
        return []


def cmd_papers(query: str, limit: int = 5) -> int:
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f_oa = pool.submit(_search_openalex, query, limit)
        f_ax = pool.submit(_search_arxiv, query, limit)
        oa_res = f_oa.result()
        ax_res = f_ax.result()

    print(f"=== 🎓 P1 学术论文与预印本检索 (Query: '{query}') ===")
    print(f"\n--- OpenAlex 同行评议与高引文献 ({len(oa_res)} 篇) ---")
    for idx, p in enumerate(oa_res, 1):
        print(f"{idx}. [{p['year']} | {p['venue']} | 被引:{p['citations']}] {p['title']}")
        print(f"   作者: {p['authors']} | DOI/URL: {p['url']}")
        if p["abstract"]:
            print(f"   摘要核心: {p['abstract']}")

    print(f"\n--- arXiv 前沿预印本 ({len(ax_res)} 篇) ---")
    for idx, p in enumerate(ax_res, 1):
        print(f"{idx}. [{p['year']} | arXiv] {p['title']}")
        print(f"   作者: {p['authors']} | URL: {p['url']}")
        if p["abstract"]:
            print(f"   摘要核心: {p['abstract']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="专题深挖前置探查与学术/本地情报工具箱 v3.5")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="创建标准化专题深挖工作目录与 sources/ 子目录")
    p_init.add_argument("slug", help="英文短横线专题标识，如 ai-verification-debt")
    p_init.add_argument("--date", default=None, help="日期 YYYY-MM-DD（默认今日 CST）")

    p_seeds = sub.add_parser("local-seeds", help="在本地快讯、7d演讲雷达、周线索库与专题库中检索双向种子")
    p_seeds.add_argument("keywords", nargs="+", help="1 个或多个检索关键词")

    p_papers = sub.add_parser("papers", help="并发检索 OpenAlex 与 arXiv 一手学术文献")
    p_papers.add_argument("query", help="英文或双语检索主题词")
    p_papers.add_argument("--limit", type=int, default=5, help="单库返回上限 (默认 5)")

    args = parser.parse_args()
    if args.cmd == "init":
        return cmd_init(args.slug, args.date)
    if args.cmd == "local-seeds":
        return cmd_local_seeds(args.keywords)
    if args.cmd == "papers":
        return cmd_papers(args.query, args.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
