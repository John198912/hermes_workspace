#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
speech_radar.py — 名人关键演讲、宏观思想家与深度长对谈采集打捞引擎 (v3.0)
==========================================================================
设计目标（Context Engineering 适配）：
  1. 解决传统 24h 快讯漏采低频高价值名人演讲（如 Yuval Noah Harari、Ray Dalio、Howard Marks、
     Dario Amodei 等在 YouTube / 达沃斯 / TED / 顶级播客 / Substack 的关键发声）的盲区。
  2. 采用 7 天（可调）滚动雷达窗口 + 独立演讲指纹库（fingerprints_speeches.json），
     既不错过一周内的重磅思想交锋，又严防将数月前的陈旧视频当作今日新闻（防 AP-2）。
  3. 逐字稿高信噪比切片（Anti-Context-Rot）：调用本地 .venv 的 youtube-transcript-api 拉取字幕后，
     自动聚合为 90 秒语义块并按「论断强度 + 数据密度 + 转折张力」打分，全量落盘至
     reports/hotspot/speeches/，仅向 Agent 标准输出返回精炼的 Top 金句时间窗索引。

用法：
  python3 skills/hotspot-research/scripts/speech_radar.py scan [--days 7] [--vip-only]
  python3 skills/hotspot-research/scripts/speech_radar.py extract <youtube_url_or_id> [--top 10]
  python3 skills/hotspot-research/scripts/speech_radar.py queries [--person harari]
"""

import argparse
import concurrent.futures
import gzip
import hashlib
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
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

warnings.filterwarnings("ignore")
CST = timezone(timedelta(hours=8))


def get_project_root() -> Path:
    if "HOTSPOT_DIR" in os.environ and os.path.exists(os.environ["HOTSPOT_DIR"]):
        return Path(os.environ["HOTSPOT_DIR"]).resolve()
    cwd = Path.cwd().resolve()
    if (cwd / "config" / "sources_registry.json").exists() or (cwd / "reports" / "hotspot").exists():
        return cwd
    script_dir = Path(__file__).resolve().parent
    for ancestor in [script_dir.parent, script_dir.parent.parent, script_dir.parent.parent.parent]:
        if (ancestor / "config").exists() and (ancestor / "reports").exists():
            return ancestor
    return cwd


PROJECT_ROOT = get_project_root()
CONFIG_FILE = PROJECT_ROOT / "config" / "sources_registry.json"
DATA_DIR = PROJECT_ROOT / "reports" / "hotspot"
SPEECH_DIR = DATA_DIR / "speeches"
SPEECH_FP_FILE = DATA_DIR / "fingerprints_speeches.json"


def _ssl_ctx() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def fetch_text(url: str, timeout: int = 10, extra_headers: Optional[Dict[str, str]] = None) -> Optional[str]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
        ),
        "Accept": "*/*",
        "Accept-Encoding": "gzip",
    }
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_ssl_ctx()) as resp:
            raw = resp.read()
            if resp.info().get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            return raw.decode("utf-8", errors="replace")
    except Exception:
        return None


def strip_html(raw_text: str, max_len: int = 420) -> str:
    if not raw_text:
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", raw_text)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def parse_any_datetime(dt_str: str) -> Optional[datetime]:
    if not dt_str:
        return None
    s = dt_str.strip()
    try:
        # RFC 2822 (RSS pubDate)
        if "," in s or any(m in s for m in ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")):
            dt = parsedate_to_datetime(s)
            return dt.astimezone(CST) if dt.tzinfo else dt.replace(tzinfo=timezone.utc).astimezone(CST)
    except Exception:
        pass
    try:
        # ISO 8601 (Atom / YouTube / Apple Podcasts)
        iso = s.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        return dt.astimezone(CST) if dt.tzinfo else dt.replace(tzinfo=timezone.utc).astimezone(CST)
    except Exception:
        return None


def load_registry() -> Dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_speech_fp() -> Dict:
    if SPEECH_FP_FILE.exists():
        try:
            return json.loads(SPEECH_FP_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_speech_fp(fp_data: Dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # 清理超过 45 天的旧记录
    cutoff = datetime.now(CST) - timedelta(days=45)
    cleaned = {}
    for k, v in fp_data.items():
        ts = parse_any_datetime(v.get("first_seen", ""))
        if not ts or ts >= cutoff:
            cleaned[k] = v
    SPEECH_FP_FILE.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")


def match_vip_thinkers(text: str, vip_list: List[Dict]) -> Tuple[List[str], List[str]]:
    matched_names = []
    rec_structures = []
    lower_t = text.lower()
    for person in vip_list:
        for alias in person.get("aliases", []):
            # 对短英文词做词边界匹配，避免误伤
            if re.match(r"^[a-zA-Z\s.-]+$", alias) and len(alias) <= 6:
                ok = bool(re.search(rf"\b{re.escape(alias.lower())}\b", lower_t))
            else:
                ok = alias.lower() in lower_t
            if ok:
                matched_names.append(person["name"])
                for st in person.get("recommended_structures", []):
                    if st not in rec_structures:
                        rec_structures.append(st)
                break
    return matched_names, rec_structures


def is_topic_relevant(text: str) -> bool:
    kws = [
        "ai", "artificial intelligence", "agent", "llm", "model", "robot", "compute",
        "debt", "cycle", "economy", "bubble", "market", "order", "human", "future",
        "software", "code", "startup", "founder", "creator", "work", "job", "power",
        "trust", "institution", "chip", "gpu", "quantum", "energy", "china", "us",
        "大模型", "人工智能", "智能体", "创业", "周期", "泡沫", "债务", "个体", "算力", "芯片",
    ]
    tl = text.lower()
    return any(k in tl for k in kws)


# ============================================================
# 三大并发扫描器：YouTube Atom + RSS/Substack + Apple Podcasts
# ============================================================
def _scan_youtube_channel(ch: Dict, cutoff: datetime, vip_list: List[Dict]) -> List[Dict]:
    cid = ch["channel_id"]
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
    xml_txt = fetch_text(url, timeout=10)
    if not xml_txt:
        return []
    out = []
    try:
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "yt": "http://www.youtube.com/xml/schemas/2015",
            "media": "http://search.yahoo.com/mrss/",
        }
        root = ET.fromstring(xml_txt)
        for entry in root.findall("atom:entry", ns)[:8]:
            title = (entry.findtext("atom:title", "", ns) or "").strip()
            pub_raw = (entry.findtext("atom:published", "", ns) or "").strip()
            vid = (entry.findtext("yt:videoId", "", ns) or "").strip()
            link_el = entry.find("atom:link", ns)
            link = link_el.attrib.get("href", f"https://www.youtube.com/watch?v={vid}") if link_el is not None else f"https://www.youtube.com/watch?v={vid}"
            # 跳过明显的 Shorts（通常带 #shorts 标签）除非命中 VIP
            desc_el = entry.find("media:group/media:description", ns)
            desc = strip_html(desc_el.text if desc_el is not None and desc_el.text else "", 380)

            pub_dt = parse_any_datetime(pub_raw)
            if not pub_dt or pub_dt < cutoff:
                continue

            combined = f"{ch['name']} {title} {desc}"
            vips, structs = match_vip_thinkers(combined, vip_list)
            is_short = "/shorts/" in link or "#shorts" in title.lower()
            is_vip = bool(vips) or bool(ch.get("always_vip"))
            if is_short and not vips:
                continue
            if not is_vip and not is_topic_relevant(combined):
                continue

            out.append({
                "id": f"yt:{vid}" if vid else hashlib.md5(link.encode()).hexdigest()[:12],
                "video_id": vid,
                "title": (f"[Short] {title}" if is_short else title),
                "source": f"YouTube · {ch['name']}",
                "url": link,
                "published_at": pub_dt.isoformat(),
                "published_cst": pub_dt.strftime("%Y-%m-%d %H:%M CST"),
                "age_hours": round((datetime.now(CST) - pub_dt).total_seconds() / 3600, 1),
                "tier": "S" if (vips and not is_short) else ch.get("tier", "A"),
                "medium": "video_short" if is_short else "video_speech",
                "is_short": is_short,
                "vip_hit": bool(vips),
                "matched_thinkers": vips,
                "recommended_structures": structs,
                "snippet": desc[:300],
                "tags": ch.get("tags", []) + (["VIP名人命中"] if vips else []),
                "transcript_cmd": f"python3 skills/hotspot-research/scripts/speech_radar.py extract {vid}" if vid else "",
            })
    except Exception:
        return []
    return out


def _scan_rss_feed(feed: Dict, cutoff: datetime, vip_list: List[Dict]) -> List[Dict]:
    xml_txt = fetch_text(feed["url"], timeout=10)
    if not xml_txt:
        return []
    out = []
    try:
        root = ET.fromstring(xml_txt)
        items = root.findall(".//item")
        if items:
            for it in items[:6]:
                title = strip_html(it.findtext("title", ""), 180)
                link = (it.findtext("link", "") or "").strip()
                pub_raw = (it.findtext("pubDate", "") or "").strip()
                desc = strip_html(it.findtext("description", ""), 360)
                pub_dt = parse_any_datetime(pub_raw)
                if not pub_dt or pub_dt < cutoff:
                    continue
                combined = f"{feed['name']} {title} {desc}"
                vips, structs = match_vip_thinkers(combined, vip_list)
                out.append({
                    "id": hashlib.md5(f"{feed['name']}|{link or title}".encode()).hexdigest()[:14],
                    "video_id": "",
                    "title": title,
                    "source": feed["name"],
                    "url": link,
                    "published_at": pub_dt.isoformat(),
                    "published_cst": pub_dt.strftime("%Y-%m-%d %H:%M CST"),
                    "age_hours": round((datetime.now(CST) - pub_dt).total_seconds() / 3600, 1),
                    "tier": feed.get("tier", "A"),
                    "medium": "essay_newsletter",
                    "clock": feed.get("clock", "7d_speech_radar"),
                    "vip_hit": bool(vips),
                    "matched_thinkers": vips,
                    "recommended_structures": structs,
                    "snippet": desc[:300],
                    "tags": feed.get("tags", []),
                    "transcript_cmd": "",
                })
        else:
            ns = {"a": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("a:entry", ns)[:6]:
                title = strip_html(entry.findtext("a:title", "", ns), 180)
                pub_raw = entry.findtext("a:published", "", ns) or entry.findtext("a:updated", "", ns) or ""
                link_el = entry.find("a:link", ns)
                link = link_el.attrib.get("href", "") if link_el is not None else ""
                summary = strip_html(entry.findtext("a:summary", "", ns) or entry.findtext("a:content", "", ns), 360)
                pub_dt = parse_any_datetime(pub_raw)
                if not pub_dt or pub_dt < cutoff:
                    continue
                combined = f"{feed['name']} {title} {summary}"
                vips, structs = match_vip_thinkers(combined, vip_list)
                out.append({
                    "id": hashlib.md5(f"{feed['name']}|{link or title}".encode()).hexdigest()[:14],
                    "video_id": "",
                    "title": title,
                    "source": feed["name"],
                    "url": link,
                    "published_at": pub_dt.isoformat(),
                    "published_cst": pub_dt.strftime("%Y-%m-%d %H:%M CST"),
                    "age_hours": round((datetime.now(CST) - pub_dt).total_seconds() / 3600, 1),
                    "tier": feed.get("tier", "A"),
                    "medium": "essay_newsletter",
                    "clock": feed.get("clock", "7d_speech_radar"),
                    "vip_hit": bool(vips),
                    "matched_thinkers": vips,
                    "recommended_structures": structs,
                    "snippet": summary[:300],
                    "tags": feed.get("tags", []),
                    "transcript_cmd": "",
                })
    except Exception:
        return []
    return out


def _scan_apple_podcast(pod: Dict, cutoff: datetime, vip_list: List[Dict]) -> List[Dict]:
    cid = pod["collection_id"]
    url = f"https://itunes.apple.com/lookup?id={cid}&entity=podcastEpisode&limit=4"
    txt = fetch_text(url, timeout=10)
    if not txt:
        return []
    out = []
    try:
        data = json.loads(txt)
        for ep in data.get("results", []):
            if ep.get("wrapperType") != "podcastEpisode":
                continue
            title = (ep.get("trackName", "") or "").strip()
            pub_raw = ep.get("releaseDate", "")
            pub_dt = parse_any_datetime(pub_raw)
            if not pub_dt or pub_dt < cutoff:
                continue
            desc = strip_html(ep.get("description", "") or ep.get("shortDescription", ""), 360)
            dur_min = int((ep.get("trackTimeMillis") or 0) / 60000)
            link = ep.get("trackViewUrl") or ep.get("episodeUrl") or ""
            combined = f"{pod['name']} {title} {desc}"
            vips, structs = match_vip_thinkers(combined, vip_list)
            out.append({
                "id": f"pod:{ep.get('trackId', hashlib.md5(title.encode()).hexdigest()[:10])}",
                "video_id": "",
                "title": f"{title}" + (f" ({dur_min}min)" if dur_min else ""),
                "source": f"播客 · {pod['name']}",
                "url": link,
                "published_at": pub_dt.isoformat(),
                "published_cst": pub_dt.strftime("%Y-%m-%d %H:%M CST"),
                "age_hours": round((datetime.now(CST) - pub_dt).total_seconds() / 3600, 1),
                "tier": pod.get("tier", "S"),
                "medium": "podcast_dialogue",
                "vip_hit": bool(vips),
                "matched_thinkers": vips,
                "recommended_structures": structs,
                "snippet": desc[:300],
                "tags": pod.get("tags", []),
                "transcript_cmd": "",
            })
    except Exception:
        return []
    return out


def run_radar_scan(days: int = 7, vip_only: bool = False, mark_seen: bool = True) -> Dict:
    reg = load_registry()
    vip_list = reg.get("vip_thinkers", [])
    cutoff = datetime.now(CST) - timedelta(days=days)
    fp_store = load_speech_fp()

    tasks = []
    items: List[Dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for ch in reg.get("youtube_speech_channels", []):
            tasks.append(pool.submit(_scan_youtube_channel, ch, cutoff, vip_list))
        for feed in reg.get("rss_atom_feeds", []):
            tasks.append(pool.submit(_scan_rss_feed, feed, cutoff, vip_list))
        for pod in reg.get("apple_podcasts", []):
            tasks.append(pool.submit(_scan_apple_podcast, pod, cutoff, vip_list))

        for fut in concurrent.futures.as_completed(tasks):
            try:
                items.extend(fut.result())
            except Exception:
                pass

    # 去重与状态标注
    deduped: Dict[str, Dict] = {}
    now_iso = datetime.now(CST).isoformat()
    for it in items:
        if vip_only and not (it.get("vip_hit") or it.get("tier") == "S"):
            continue
        uid = it["id"]
        if uid in deduped:
            continue
        prev = fp_store.get(uid)
        it["is_new_to_radar"] = prev is None
        it["seen_count"] = (prev.get("seen_count", 0) + 1) if prev else 1
        if mark_seen:
            fp_store[uid] = {
                "title": it["title"][:120],
                "source": it["source"],
                "published_cst": it["published_cst"],
                "first_seen": prev.get("first_seen", now_iso) if prev else now_iso,
                "last_seen": now_iso,
                "seen_count": it["seen_count"],
            }
        deduped[uid] = it

    if mark_seen:
        save_speech_fp(fp_store)

    # 排序：新信号优先 -> 非Short长演讲优先 -> VIP 名人命中优先 -> S级优先 -> 发布时间倒序
    sorted_items = sorted(
        deduped.values(),
        key=lambda x: (
            1 if x.get("is_new_to_radar") else 0,
            0 if x.get("is_short") else 1,
            1 if x.get("vip_hit") else 0,
            1 if x.get("tier") == "S" else 0,
            -x.get("age_hours", 9999),
        ),
        reverse=True,
    )

    result = {
        "generated_at": now_iso,
        "window_days": days,
        "total_found": len(sorted_items),
        "new_signals": sum(1 for x in sorted_items if x.get("is_new_to_radar")),
        "vip_hits": sum(1 for x in sorted_items if x.get("vip_hit")),
        "items": sorted_items,
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_json = DATA_DIR / "speech_radar_latest.json"
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


# ============================================================
# YouTube 逐字稿高信号密度提取器（Anti-Context-Rot）
# ============================================================
def extract_video_id(input_str: str) -> Optional[str]:
    if re.match(r"^[a-zA-Z0-9_-]{11}$", input_str.strip()):
        return input_str.strip()
    for pat in [
        r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/live/)([a-zA-Z0-9_-]{11})",
        r"youtube\.com/embed/([a-zA-Z0-9_-]{11})",
    ]:
        m = re.search(pat, input_str)
        if m:
            return m.group(1)
    return None


def _score_window(text: str) -> float:
    """对 90 秒逐字稿语义块计算『阿卷内容弹药密度分』"""
    score = 0.0
    tl = text.lower()
    # 1. 核心论断与反常识转折词
    thesis_markers = [
        "for the first time", "the biggest risk", "the real question", "people think",
        "contrary to", "most important", "fundamental", "paradigm", "in history",
        "here is the problem", "what nobody talks about", "the truth is", "my principle",
        "debt cycle", "bubble", "trust", "institution", "bureaucracy", "agent", "autonomy",
        "power", "leverage", "verification", "intelligence",
        "最重要", "本质", "第一性", "周期", "泡沫", "最大的风险", "反直觉", "真正的壁垒",
    ]
    for m in thesis_markers:
        if m in tl:
            score += 2.5
    # 2. 数字与账本密度（年份、百分比、金额、倍数）
    nums = re.findall(r"\b\d+(?:\.\d+)?(?:\s*%|\s*x|\s*billion|\s*trillion|\s*million|\s*years?)\b", tl)
    score += min(len(nums) * 2.0, 8.0)
    # 3. 信息长度适中加分（排除纯寒暄/广告口播短段）
    words = len(text.split())
    if words >= 120:
        score += 1.5
    if any(ad in tl for ad in ["sponsor", "subscribe to", "patreon", "brought to you by", "discount code"]):
        score -= 6.0
    return round(score, 2)


def run_transcript_extract(target: str, top_k: int = 10) -> int:
    # 自动切换至项目 .venv/bin/python3（其中预装了 Python 3.12 + youtube-transcript-api）
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except ImportError:
        venv_py = PROJECT_ROOT / ".venv" / "bin" / "python3"
        if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve():
            os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve())] + sys.argv[1:])
        print(
            "[ERROR] 当前环境未安装 youtube-transcript-api，且未找到 .venv/bin/python3。\n"
            "请执行: .venv/bin/pip install youtube-transcript-api 或使用 search_web 检索演讲摘要。",
            file=sys.stderr,
        )
        return 3

    vid = extract_video_id(target)
    if not vid:
        print(f"[ERROR] 无法识别 YouTube Video ID: {target}", file=sys.stderr)
        return 1

    # 获取视频标题与频道元信息（免 API Key oEmbed）
    meta_title, meta_author = vid, "Unknown Channel"
    oembed_txt = fetch_text(f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json", timeout=6)
    if oembed_txt:
        try:
            oe = json.loads(oembed_txt)
            meta_title = oe.get("title", vid)
            meta_author = oe.get("author_name", "Unknown")
        except Exception:
            pass

    raw_entries: List[Dict] = []
    lang_used = "unknown"
    try:
        api = YouTubeTranscriptApi()
        tlist = api.list(vid)
        preferred = ["en", "en-US", "en-GB", "zh-Hans", "zh-CN", "zh-Hant", "zh"]
        chosen = None
        try:
            chosen = tlist.find_manually_created_transcript(preferred)
        except Exception:
            try:
                chosen = tlist.find_generated_transcript(preferred)
            except Exception:
                avail = list(tlist)
                if avail:
                    chosen = avail[0]
        if not chosen:
            print(f"[WARN] 视频 {vid} 暂无公开字幕轨，请改用 search_web 查询演讲报道与文字实录。", file=sys.stderr)
            return 2
        fetched = chosen.fetch()
        lang_used = getattr(chosen, "language_code", None) or getattr(chosen, "language", "en")
        raw_entries = [{"start": float(s.start), "text": s.text.replace("\n", " ").strip()} for s in fetched.snippets]
    except (AttributeError, TypeError):
        try:
            legacy = YouTubeTranscriptApi.get_transcript(vid, languages=["en", "zh-Hans", "zh-CN", "zh"])
            lang_used = "legacy"
            raw_entries = [{"start": float(x["start"]), "text": x["text"].replace("\n", " ").strip()} for x in legacy]
        except Exception as e:
            print(f"[WARN] 字幕获取受限 ({e})，建议使用 search_web 检索文字稿。", file=sys.stderr)
            return 2
    except Exception as e:
        print(f"[WARN] 字幕获取失败 ({e})，建议使用 search_web 检索文字稿。", file=sys.stderr)
        return 2

    if not raw_entries:
        print(f"[WARN] 视频 {vid} 字幕为空。", file=sys.stderr)
        return 2

    # 按 90 秒时间窗聚合语义块
    WINDOW_SEC = 90.0
    windows: List[Dict] = []
    bucket_texts: List[str] = []
    bucket_start = raw_entries[0]["start"]
    last_end = bucket_start

    for ent in raw_entries:
        st = ent["start"]
        if st - bucket_start >= WINDOW_SEC and bucket_texts:
            joined = re.sub(r"\s+", " ", " ".join(bucket_texts)).strip()
            windows.append({
                "start": bucket_start,
                "end": st,
                "ts_range": f"{int(bucket_start // 60):02d}:{int(bucket_start % 60):02d}-{int(st // 60):02d}:{int(st % 60):02d}",
                "text": joined,
                "score": _score_window(joined),
            })
            bucket_texts = []
            bucket_start = st
        bucket_texts.append(ent["text"])
        last_end = st

    if bucket_texts:
        joined = re.sub(r"\s+", " ", " ".join(bucket_texts)).strip()
        windows.append({
            "start": bucket_start,
            "end": last_end,
            "ts_range": f"{int(bucket_start // 60):02d}:{int(bucket_start % 60):02d}-{int(last_end // 60):02d}:{int(last_end % 60):02d}",
            "text": joined,
            "score": _score_window(joined),
        })

    # 选出得分最高的 Top K 时间窗，并按原视频时间顺序排列便于理解演进脉络
    top_windows = sorted(windows, key=lambda w: w["score"], reverse=True)[:top_k]
    top_windows_chrono = sorted(top_windows, key=lambda w: w["start"])

    # 全量逐字稿与高光索引写入本地文件（供 read_file 按行精读，不污染当前上下文）
    SPEECH_DIR.mkdir(parents=True, exist_ok=True)
    today_s = datetime.now(CST).strftime("%Y-%m-%d")
    out_md = SPEECH_DIR / f"{today_s}_{vid}.md"
    total_min = int(last_end // 60)

    md_lines = [
        f"# 🎤 演讲/对谈逐字稿弹药包：{meta_title}",
        "",
        f"- **频道/讲者**：{meta_author}",
        f"- **原始链接**：https://www.youtube.com/watch?v={vid}",
        f"- **字幕语言**：`{lang_used}` | **总时长**：约 `{total_min}` 分钟 | **语义窗口数**：`{len(windows)}` 段",
        f"- **提取时间**：`{datetime.now(CST).strftime('%Y-%m-%d %H:%M CST')}`",
        "",
        "---",
        "",
        f"## ⚡ Top {len(top_windows_chrono)} 高密度论断与原话时间窗（按时间正序）",
        "",
    ]
    for idx, w in enumerate(top_windows_chrono, 1):
        md_lines.append(f"### [{idx}] `{w['ts_range']}` (弹药密度分: {w['score']})")
        md_lines.append(f"> {w['text']}")
        md_lines.append("")

    md_lines.append("---")
    md_lines.append("## 📜 全量分段时间轴逐字稿（90s/段，供 `read_file` 按行精查上下文）")
    md_lines.append("")
    for idx, w in enumerate(windows, 1):
        md_lines.append(f"**[{w['ts_range']}]** {w['text']}")
        md_lines.append("")

    out_md.write_text("\n".join(md_lines), encoding="utf-8")

    # 仅向 stdout 输出紧凑摘要（约 2~3KB，严防 Context Rot）
    zh_target = out_md.with_name(f"{out_md.stem}_zh.md")
    restore_target = out_md.with_name(f"{out_md.stem}_restore.md")
    is_native_zh = str(lang_used).lower().startswith("zh")

    print(f"=== SPEECH TRANSCRIPT DIGEST: {meta_title} ===")
    print(f"Channel: {meta_author} | Duration: ~{total_min} min | URL: https://www.youtube.com/watch?v={vid}")
    print(f"Saved Full Archive: {out_md}")
    if is_native_zh:
        print("Companion ZH Target: (Native ZH, skip _zh.md)")
    else:
        print(f"Companion ZH Target: {zh_target}")
    print(f"Companion Restore Target: {restore_target}")
    print(
        "Next Step (3-Artifact Rule v3.1): Run `agy_speech_translate_restore.py` (phase_mode=\"map_only\") via `run_workflow` "
        "for full Chinese translation (_zh.md) + map extract, then generate `_restore.md` via `/video-deep-restore` (full) and verify gate."
    )
    print(f"--- Top {len(top_windows_chrono)} High-Signal Verbatim Windows (Chronological) ---")
    for w in top_windows_chrono:
        snippet = w["text"][:360] + ("..." if len(w["text"]) > 360 else "")
        print(f"[{w['ts_range']}] (score={w['score']}) {snippet}")
    return 0


def print_search_queries(person_filter: Optional[str] = None) -> None:
    reg = load_registry()
    print("=== 名人闭门峰会/最新演讲联网检索算子包 (供 Antigravity `search_web` 调用) ===")
    for p in reg.get("vip_thinkers", []):
        if person_filter and person_filter.lower() not in (p["id"] + " " + p["name"]).lower():
            continue
        print(f"\n👤 {p['name']}")
        print(f"   关注母题: {p['focus']}")
        print(f"   适配阿卷结构: {', '.join(p.get('recommended_structures', []))}")
        qs = p.get("search_queries") or [
            f"\"{p['aliases'][0]}\" (speech OR keynote OR interview OR transcript) 2026"
        ]
        for q in qs:
            print(f"   🔍 search_web: {q}")


def print_speech_status(date_filter: Optional[str] = None) -> int:
    raw_pat = re.compile(r"^(\d{4}-\d{2}-\d{2})_([A-Za-z0-9_-]{11})\.md$")
    if not SPEECH_DIR.exists():
        print(f"演讲归档目录尚未创建: {SPEECH_DIR}")
        return 0

    raw_files = sorted(
        [p for p in SPEECH_DIR.glob("*.md") if raw_pat.match(p.name) and (not date_filter or p.name.startswith(date_filter))],
        reverse=True,
    )
    print(f"=== 🎤 演讲逐字稿三件套完整性盘点 ({SPEECH_DIR}) ===")
    if date_filter:
        print(f"日期过滤: {date_filter}")
    print(f"原始逐字稿数: {len(raw_files)}")
    print("-" * 86)

    missing_items = []
    for raw in raw_files:
        txt = raw.read_text(encoding="utf-8", errors="replace")[:1500]
        lang_m = re.search(r"\*\*字幕语言\*\*[：:]\s*`([^`]+)`", txt)
        lang = lang_m.group(1).strip() if lang_m else "unknown"
        is_native_zh = lang.lower().startswith("zh")

        zh_path = raw.with_name(f"{raw.stem}_zh.md")
        res_path = raw.with_name(f"{raw.stem}_restore.md")

        raw_ok = raw.stat().st_size > 1024
        if is_native_zh:
            zh_cell = "豁免(原片ZH)"
            zh_ok = True
        else:
            zh_ok = zh_path.exists() and zh_path.stat().st_size > 2048
            zh_cell = f"✅ {zh_path.stat().st_size // 1024}KB" if zh_ok else "❌ 缺失"

        res_ok = False
        if res_path.exists() and res_path.stat().st_size > 4000:
            res_head = res_path.read_text(encoding="utf-8", errors="replace")[:800]
            res_ok = "restore_mode:" in res_head
        res_cell = f"✅ {res_path.stat().st_size // 1024}KB" if res_ok else "❌ 缺失"
        raw_cell = f"✅ {raw.stat().st_size // 1024}KB" if raw_ok else "❌ 过小"

        print(f"{raw.stem:<24} | lang={lang:<6} | 原文 {raw_cell:<9} | 中文精译 {zh_cell:<12} | 深度还原 {res_cell}")
        if not (raw_ok and zh_ok and res_ok):
            gaps = []
            if not zh_ok:
                gaps.append("_zh.md")
            if not res_ok:
                gaps.append("_restore.md")
            missing_items.append((raw.name, gaps))

    print("-" * 86)
    complete_cnt = len(raw_files) - len(missing_items)
    print(f"三件套齐备: {complete_cnt}/{len(raw_files)} | 待补齐: {len(missing_items)}")
    if missing_items:
        print("缺口清单:")
        for fname, gaps in missing_items:
            print(f"  - {fname}: 缺 {', '.join(gaps)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="名人关键演讲与深度思想雷达引擎 (v3.0)")
    sub = parser.add_subparsers(dest="cmd")

    p_scan = sub.add_parser("scan", help="并发扫描 7d 名人演讲、顶级播客与深度长文雷达")
    p_scan.add_argument("--days", type=int, default=7, help="回溯天数窗口（默认日报 7 天，周报可设 14 天）")
    p_scan.add_argument("--vip-only", action="store_true", help="仅输出 VIP 思想家或 S 级源信号")
    p_scan.add_argument("--json", action="store_true", help="直接向 stdout 输出 JSON")
    p_scan.add_argument("--dry-run", action="store_true", help="不更新 fingerprints_speeches.json")

    p_ext = sub.add_parser("extract", help="提取 YouTube 演讲逐字稿并切片输出高密度原话窗口")
    p_ext.add_argument("target", help="YouTube URL 或 11 位 Video ID")
    p_ext.add_argument("--top", type=int, default=10, help="返回最高密度的语义时间窗数量")

    p_q = sub.add_parser("queries", help="输出针对特定思想家的 search_web 检索式")
    p_q.add_argument("--person", default=None, help="按人名或 ID 过滤（如 harari, dalio）")

    p_st = sub.add_parser("status", help="盘点演讲逐字稿三件套（原文/_zh/_restore）齐备状态")
    p_st.add_argument("--date", default=None, help="按日期前缀过滤（如 2026-11-20）")

    args = parser.parse_args()
    cmd = args.cmd or "scan"

    if cmd == "scan":
        days = getattr(args, "days", 7)
        vip_only = getattr(args, "vip_only", False)
        as_json = getattr(args, "json", False)
        dry_run = getattr(args, "dry_run", False)
        res = run_radar_scan(days=days, vip_only=vip_only, mark_seen=not dry_run)
        if as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(
                f"=== 🎤 名人演讲与深度思想雷达 ({days}d 窗口) ===\n"
                f"总命中: {res['total_found']} 条 | 🆕 新发现: {res['new_signals']} 条 | ⭐ VIP名人命中: {res['vip_hits']} 条\n"
                f"详细 JSON 已落盘: {DATA_DIR / 'speech_radar_latest.json'}\n"
            )
            for idx, it in enumerate(res["items"][:25], 1):
                badge = "🆕" if it.get("is_new_to_radar") else f"已追踪({it.get('seen_count', 1)})"
                vip_tag = f" | 🎯VIP: {', '.join(it['matched_thinkers'])}" if it.get("vip_hit") else ""
                st_tag = f" | 🧭推荐结构: {', '.join(it['recommended_structures'][:2])}" if it.get("recommended_structures") else ""
                print(f"{idx:02d}. [{badge}][{it['tier']}][{it['published_cst']}] {it['title']}")
                print(f"    来源: {it['source']} | URL: {it['url']}{vip_tag}{st_tag}")
                if it.get("snippet"):
                    print(f"    摘要: {it['snippet'][:180]}")
                if it.get("transcript_cmd"):
                    print(f"    逐字稿打捞: `{it['transcript_cmd']}`")
        return 0

    if cmd == "extract":
        return run_transcript_extract(args.target, top_k=args.top)

    if cmd == "queries":
        print_search_queries(args.person)
        return 0

    if cmd == "status":
        return print_speech_status(args.date)

    return 0


if __name__ == "__main__":
    sys.exit(main())
