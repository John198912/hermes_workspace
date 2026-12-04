#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
yt_transcript.py — 视频演讲逐字稿切片 & 播客章节时间码双栖打捞工具 (v3.5)
================================================================================
修复与升级：
  1. 自动无感切换 `.venv/bin/python3`：即使使用系统默认 python3 调用也不再报依赖缺失错误。
  2. 抗上下文腐化（Anti-Context-Rot）：新增 `--digest`（高密模式，默认返回 Top 12 语义时间窗）
     与 `--save <path>`（全量时间轴逐字稿落盘至话题 `sources/` 目录），兼容原有 `--format text|json`。
  3. 新增 `--podcast <关键词或Apple Collection ID>`：直接通过 Apple Podcasts 官方免鉴权 API
     与播客 RSS 提取完整 Show Notes、嘉宾介绍与 `00:00` 章节时间码（中英文播客通吃，不再依赖 Brave snippets）。

用法:
  # 模式 1：提取 YouTube 高信号原话切片并归档全量逐字稿（推荐用于长视频深挖！）
  python3 skills/hotspot-topic-excavator/scripts/yt_transcript.py <video_id_or_url> --digest --save sources/yt_talk.md

  # 模式 2：提取 Apple Podcasts 播客单集 Show Notes 与章节时间码（如张小珺、硅谷101、Naval、Lex Fridman）
  python3 skills/hotspot-topic-excavator/scripts/yt_transcript.py --podcast "张小珺" --limit 3
"""

import argparse
import gzip
import html as html_lib
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
import warnings
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional

warnings.filterwarnings("ignore")


def get_project_root() -> Path:
    cwd = Path.cwd().resolve()
    if (cwd / ".venv").exists() or (cwd / "reports").exists():
        return cwd
    script_dir = Path(__file__).resolve().parent
    for anc in [script_dir.parent, script_dir.parent.parent, script_dir.parent.parent.parent]:
        if (anc / ".venv").exists() or (anc / "reports").exists():
            return anc
    return cwd


PROJECT_ROOT = get_project_root()


def _http_text(url: str, timeout: int = 12) -> Optional[str]:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept-Encoding": "gzip",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            raw = r.read()
            if r.info().get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            return raw.decode("utf-8", errors="replace")
    except Exception:
        return None


def extract_video_id(input_str: str) -> Optional[str]:
    s = input_str.strip()
    if re.match(r"^[a-zA-Z0-9_-]{11}$", s):
        return s
    for pat in [
        r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/live/)([a-zA-Z0-9_-]{11})",
        r"youtube\.com/embed/([a-zA-Z0-9_-]{11})",
        r"youtube\.com/v/([a-zA-Z0-9_-]{11})",
    ]:
        m = re.search(pat, s)
        if m:
            return m.group(1)
    return None


def score_semantic_window(text: str) -> float:
    score = 0.0
    tl = text.lower()
    markers = [
        "for the first time", "the biggest risk", "the real question", "people think",
        "contrary to", "most important", "fundamental", "paradigm", "in history",
        "here is the problem", "the truth is", "principle", "because", "however",
        "debt", "cycle", "bubble", "trust", "agent", "autonomy", "verification", "cost",
        "本质", "核心", "最重要", "反直觉", "第一性", "壁垒", "风险", "账本",
    ]
    for m in markers:
        if m in tl:
            score += 2.2
    nums = re.findall(r"\b\d+(?:\.\d+)?(?:\s*%|\s*x|\s*billion|\s*trillion|\s*million|\s*years?)\b", tl)
    score += min(len(nums) * 2.0, 8.0)
    if len(text.split()) >= 100:
        score += 1.5
    if any(ad in tl for ad in ["sponsor", "subscribe", "discount code", "brought to you by"]):
        score -= 6.0
    return round(score, 2)


def fetch_podcast_episodes(query_or_id: str, limit: int = 3, save_path: Optional[str] = None) -> int:
    cid = None
    if query_or_id.strip().isdigit():
        cid = int(query_or_id.strip())
    else:
        q_url = f"https://itunes.apple.com/search?term={urllib.parse.quote(query_or_id)}&media=podcast&entity=podcast&limit=3"
        txt = _http_text(q_url)
        if txt:
            data = json.loads(txt)
            results = data.get("results", [])
            if results:
                cid = results[0].get("collectionId")
                print(f"[PODCAST] 匹配节目: {results[0].get('collectionName')} (ID={cid})", file=sys.stderr)

    if not cid:
        print(f"ERROR: 未找到匹配播客: {query_or_id}", file=sys.stderr)
        return 2

    ep_txt = _http_text(f"https://itunes.apple.com/lookup?id={cid}&entity=podcastEpisode&limit={limit + 1}")
    if not ep_txt:
        print("ERROR: Apple Podcasts Lookup 请求失败", file=sys.stderr)
        return 2

    data = json.loads(ep_txt)
    results = data.get("results", [])
    show_info = next((x for x in results if x.get("wrapperType") == "track" or x.get("kind") == "podcast"), {})
    episodes = [x for x in results if x.get("wrapperType") == "podcastEpisode"][:limit]

    out_lines = [f"# 🎙️ 播客深挖素材提取：{show_info.get('collectionName', query_or_id)}", ""]
    for idx, ep in enumerate(episodes, 1):
        title = ep.get("trackName", "")
        rel = ep.get("releaseDate", "")[:16].replace("T", " ")
        dur = int((ep.get("trackTimeMillis") or 0) / 60000)
        url = ep.get("trackViewUrl") or ep.get("episodeUrl") or ""
        raw_desc = ep.get("description") or ep.get("shortDescription") or ""
        clean_desc = html_lib.unescape(re.sub(r"<br\s*/?>", "\n", raw_desc, flags=re.I))
        clean_desc = re.sub(r"<[^>]+>", "", clean_desc).strip()

        # 提取章节时间戳行（如 00:00 / 12:34 / [01:05:20]）
        timecode_lines = [
            ln.strip()
            for ln in clean_desc.splitlines()
            if re.search(r"(?:^|\s|\(|\[)\d{1,2}:\d{2}(?::\d{2})?", ln)
        ]

        out_lines.append(f"## Episode {idx}: {title}")
        out_lines.append(f"- **发布时间**：`{rel}` | **时长**：`{dur} 分钟`")
        out_lines.append(f"- **单集链接**：{url}")
        if timecode_lines:
            out_lines.append("- **⏱️ 章节时间码与核心提纲**：")
            for tl in timecode_lines[:30]:
                out_lines.append(f"  - `{tl}`")
        out_lines.append("- **📝 完整 Show Notes 摘要**：")
        out_lines.append(clean_desc[:2500])
        out_lines.append("\n---\n")

    final_md = "\n".join(out_lines)
    if save_path:
        sp = Path(save_path)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(final_md, encoding="utf-8")
        print(f"[SAVED] Podcast notes -> {sp}", file=sys.stderr)

    print(final_md)
    return 0


def fetch_youtube_transcript(
    video_id: str,
    language: str = "en",
    output_format: str = "text",
    digest_mode: bool = False,
    top_k: int = 12,
    save_path: Optional[str] = None,
) -> int:
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except ImportError:
        venv_py = PROJECT_ROOT / ".venv" / "bin" / "python3"
        if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
            os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
        print("ERROR: 缺少 youtube-transcript-api 且未找到 .venv/bin/python3", file=sys.stderr)
        return 3

    meta_title, meta_author = video_id, "YouTube"
    oe_txt = _http_text(f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json", timeout=6)
    if oe_txt:
        try:
            oe = json.loads(oe_txt)
            meta_title = oe.get("title", video_id)
            meta_author = oe.get("author_name", "YouTube")
        except Exception:
            pass

    snippets_norm: List[Dict] = []
    lang_label = language
    try:
        api = YouTubeTranscriptApi()
        tlist = api.list(video_id)
        lang_candidates = [language, "en", "en-US", "zh-Hans", "zh-CN", "zh"]
        chosen = None
        try:
            chosen = tlist.find_manually_created_transcript(lang_candidates)
        except Exception:
            try:
                chosen = tlist.find_generated_transcript(lang_candidates)
            except Exception:
                avail = list(tlist)
                if avail:
                    chosen = avail[0]
        if not chosen:
            print(f"ERROR: 视频 {video_id} 无可用字幕", file=sys.stderr)
            return 2
        fetched = chosen.fetch()
        lang_label = getattr(chosen, "language_code", None) or getattr(chosen, "language", language)
        snippets_norm = [
            {"text": s.text.replace("\n", " ").strip(), "start": float(s.start), "duration": float(s.duration)}
            for s in fetched.snippets
        ]
    except (AttributeError, TypeError):
        try:
            legacy = YouTubeTranscriptApi.get_transcript(video_id, languages=[language, "en", "zh-Hans", "zh"])
            snippets_norm = [
                {"text": x["text"].replace("\n", " ").strip(), "start": float(x["start"]), "duration": float(x.get("duration", 0))}
                for x in legacy
            ]
        except Exception as e:
            print(f"ERROR: 获取字幕失败 - {e}", file=sys.stderr)
            return 2
    except Exception as e:
        print(f"ERROR: 获取字幕失败 - {e}", file=sys.stderr)
        return 2

    if not snippets_norm:
        return 2

    # 聚合为 90s 语义窗口
    windows: List[Dict] = []
    buf: List[str] = []
    w_start = snippets_norm[0]["start"]
    last_s = w_start
    for s in snippets_norm:
        if s["start"] - w_start >= 90.0 and buf:
            txt_joined = re.sub(r"\s+", " ", " ".join(buf)).strip()
            windows.append({
                "start": w_start,
                "end": s["start"],
                "ts": f"{int(w_start // 60):02d}:{int(w_start % 60):02d}-{int(s['start'] // 60):02d}:{int(s['start'] % 60):02d}",
                "text": txt_joined,
                "score": score_semantic_window(txt_joined),
            })
            buf = []
            w_start = s["start"]
        buf.append(s["text"])
        last_s = s["start"]
    if buf:
        txt_joined = re.sub(r"\s+", " ", " ".join(buf)).strip()
        windows.append({
            "start": w_start,
            "end": last_s,
            "ts": f"{int(w_start // 60):02d}:{int(w_start % 60):02d}-{int(last_s // 60):02d}:{int(last_s % 60):02d}",
            "text": txt_joined,
            "score": score_semantic_window(txt_joined),
        })

    top_wins = sorted(sorted(windows, key=lambda w: w["score"], reverse=True)[:top_k], key=lambda w: w["start"])

    if save_path:
        sp = Path(save_path)
        sp.parent.mkdir(parents=True, exist_ok=True)
        archive_lines = [
            f"# 🎬 视频逐字稿档案：{meta_title}",
            f"- **频道**：{meta_author} | **链接**：https://www.youtube.com/watch?v={video_id} | **语言**：`{lang_label}` | **总长**：约 `{int(last_s // 60)}` 分钟",
            "",
            f"## ⚡ Top {len(top_wins)} 高密度原话切片",
            "",
        ]
        for i, w in enumerate(top_wins, 1):
            archive_lines.append(f"### [{i}] `{w['ts']}` (score={w['score']})\n> {w['text']}\n")
        archive_lines.append("---\n## 📜 完整 90s 时间轴逐字稿\n")
        for w in windows:
            archive_lines.append(f"**[{w['ts']}]** {w['text']}\n")
        sp.write_text("\n".join(archive_lines), encoding="utf-8")
        print(f"[YT] 全量逐字稿已归档 -> {sp} ({len(windows)} 段)", file=sys.stderr)

    if output_format == "json":
        print(json.dumps(snippets_norm, ensure_ascii=False, indent=2))
        return 0

    # 若指定 --digest 或总时长超过 20 分钟且已提供 --save，默认输出紧凑高分窗口保护上下文
    if digest_mode or (save_path and last_s > 1200):
        print(f"=== YT HIGH-SIGNAL DIGEST: {meta_title} ({meta_author}, ~{int(last_s // 60)} min) ===")
        print(f"URL: https://www.youtube.com/watch?v={video_id}")
        if save_path:
            print(f"Full Archive: {save_path} (可使用 read_file 定向精读任意时间段)")
        print(f"--- Top {len(top_wins)} Verbatim Windows ---")
        for w in top_wins:
            print(f"[{w['ts']}] (score={w['score']}) {w['text']}")
        return 0

    for s in snippets_norm:
        m, sec = int(s["start"] // 60), int(s["start"] % 60)
        print(f"[{m:02d}:{sec:02d}] {s['text']}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="YouTube 逐字稿切片与 Apple Podcasts 时间码提取器 v3.5")
    parser.add_argument("video", nargs="?", default=None, help="YouTube 视频 ID 或 URL")
    parser.add_argument("--language", "-l", default="en", help="优先字幕语言代码 (默认: en)")
    parser.add_argument("--format", "-f", choices=["text", "json"], default="text", help="输出格式")
    parser.add_argument("--digest", action="store_true", help="输出 90s 语义聚合高密原话窗口（推荐长视频使用，防刷屏）")
    parser.add_argument("--top", type=int, default=12, help="--digest 模式返回的高光窗口数 (默认 12)")
    parser.add_argument("--save", "-s", default=None, help="将完整逐字稿或 Show Notes 保存到本地文件路径")
    parser.add_argument("--podcast", "-p", default=None, help="检索并提取 Apple Podcasts 节目单集 Show Notes 与章节时间码")
    parser.add_argument("--limit", type=int, default=3, help="--podcast 模式拉取最近单集数 (默认 3)")

    args = parser.parse_args()

    if args.podcast:
        sys.exit(fetch_podcast_episodes(args.podcast, limit=args.limit, save_path=args.save))

    if not args.video:
        parser.print_help()
        sys.exit(1)

    vid = extract_video_id(args.video)
    if not vid:
        print(f"ERROR: 无法提取有效 YouTube Video ID: {args.video}", file=sys.stderr)
        sys.exit(1)

    sys.exit(
        fetch_youtube_transcript(
            vid,
            language=args.language,
            output_format=args.format,
            digest_mode=args.digest,
            top_k=args.top,
            save_path=args.save,
        )
    )


if __name__ == "__main__":
    main()
