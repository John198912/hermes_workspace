#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hotspot_engine.py — 全景热点与名人演讲双时钟采集核心引擎 (v3.0 Antigravity 适配版)
================================================================================
架构升级亮点 (v3.0)：
  1. 双时钟信号架构（Dual-Clock Architecture）：
     - Clock A [24h_pulse]：AI 快讯、模型/产品发布、财报、GitHub 异动、HN、热搜（严格 24h 窗口）
     - Clock B [7d_speech_radar]：名人关键演讲、巅峰长对谈、宏观备忘录、深度播客
       （覆盖 Yuval Noah Harari、Ray Dalio、Howard Marks、Dario Amodei、张小珺、硅谷101 等 30+ 源）
  2. 全量保留精确时间戳字段（published_at / published_cst），彻底杜绝时间锚点丢失。
  3. 并发高速采集（ThreadPoolExecutor）+ 零第三方依赖（纯 Python 标准库）。
  4. 严守原则 #16（AM/PM 防覆盖归档）与跨日期指纹生命周期去重。

用法：
  python3 scripts/hotspot_engine.py daily             # 每日双轨全景采集并落盘
  python3 scripts/hotspot_engine.py weekly            # 每周汇总采集（14d 演讲窗）
  python3 scripts/hotspot_engine.py daily --dry-run   # 预演测试（不改写正式报告与软链接）
"""

import argparse
import concurrent.futures
import gzip
import hashlib
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import warnings
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from urllib.parse import urlparse

warnings.filterwarnings("ignore")
CST = timezone(timedelta(hours=8))


def get_project_root() -> str:
    if "HOTSPOT_DIR" in os.environ and os.path.exists(os.environ["HOTSPOT_DIR"]):
        return os.path.abspath(os.environ["HOTSPOT_DIR"])
    cwd = os.getcwd()
    if os.path.exists(os.path.join(cwd, "reports", "hotspot")) or os.path.exists(os.path.join(cwd, "config")):
        return cwd
    script_dir = os.path.dirname(os.path.realpath(__file__))
    for cand in [os.path.dirname(script_dir), os.path.dirname(os.path.dirname(script_dir))]:
        if os.path.exists(os.path.join(cand, "reports", "hotspot")) or os.path.exists(os.path.join(cand, "config")):
            return cand
    return cwd


PROJECT_ROOT = get_project_root()
DATA_DIR = os.path.join(PROJECT_ROOT, "reports", "hotspot")
CONFIG_DIR = os.path.join(PROJECT_ROOT, "config")
os.makedirs(DATA_DIR, exist_ok=True)

# 动态挂载 speech_radar.py 所在目录以便直接复用演讲雷达扫描器
SKILL_SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "skills", "hotspot-research", "scripts")
if SKILL_SCRIPTS_DIR not in sys.path and os.path.isdir(SKILL_SCRIPTS_DIR):
    sys.path.insert(0, SKILL_SCRIPTS_DIR)

DAILY_FINGERPRINT_FILE = os.path.join(DATA_DIR, "fingerprints_daily.json")
WEEKLY_FINGERPRINT_FILE = os.path.join(DATA_DIR, "fingerprints_weekly.json")

DAILY_REPORT_LATEST = os.path.join(DATA_DIR, "report_daily.md")
WEEKLY_REPORT_LATEST = os.path.join(DATA_DIR, "report_weekly.md")
DAILY_DATA_LATEST = os.path.join(DATA_DIR, "hotspot_daily.json")
WEEKLY_DATA_LATEST = os.path.join(DATA_DIR, "hotspot_weekly.json")

FINGERPRINT_DAILY_TTL_DAYS = 7
FINGERPRINT_WEEKLY_TTL_DAYS = 30

HIGH_QUALITY_SOURCES = [
    "AI HOT", "HackerNews", "GitHub", "YouTube", "播客", "Substack",
    "Harari", "Dalio", "Anthropic", "Altman", "Karpathy", "Pragmatic", "Import AI",
]
HIGH_QUALITY_EXCLUDE_THRESHOLD = 4
DEFAULT_EXCLUDE_THRESHOLD = 2
MAX_DAILY_ITEMS = 180


def _iso_to_cst_str(iso_str: str) -> str:
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        dt_cst = dt.astimezone(CST) if dt.tzinfo else dt.replace(tzinfo=timezone.utc).astimezone(CST)
        return dt_cst.strftime("%Y-%m-%d %H:%M CST")
    except Exception:
        return iso_str[:19]


def get_dated_report_path(mode: str = "daily", allow_rename: bool = True) -> str:
    """实现原则 #16：AM/PM 版本保留规则，防止单日多次运行互相覆盖。"""
    now_cst = datetime.now(CST)
    today_str = now_cst.strftime("%Y-%m-%d")
    if mode != "daily":
        iso_year, iso_week, _ = now_cst.isocalendar()
        return os.path.join(DATA_DIR, f"report_weekly_{iso_year}-W{iso_week:02d}.md")

    is_pm = now_cst.hour >= 12
    base_file = os.path.join(DATA_DIR, f"report_daily_{today_str}.md")
    am_file = os.path.join(DATA_DIR, f"report_daily_{today_str}_am.md")
    pm_file = os.path.join(DATA_DIR, f"report_daily_{today_str}_pm.md")
    pm_v2_file = os.path.join(DATA_DIR, f"report_daily_{today_str}_pm_v2.md")

    if not is_pm:
        if os.path.exists(base_file) and not os.path.exists(am_file):
            return am_file
        return base_file
    else:
        if os.path.exists(base_file) and not os.path.exists(am_file):
            if allow_rename:
                try:
                    os.rename(base_file, am_file)
                    print(f"[hotspot_engine] 遵循原则 #16：已将上午报告归档为 {os.path.basename(am_file)}")
                except Exception as e:
                    print(f"[hotspot_engine] 归档上午报告出错: {e}")
            return pm_file
        elif os.path.exists(pm_file):
            return pm_v2_file
        else:
            return pm_file


def get_dated_data_path(mode: str = "daily") -> str:
    now_cst = datetime.now(CST)
    today_str = now_cst.strftime("%Y-%m-%d")
    prefix = "hotspot_daily" if mode == "daily" else "hotspot_weekly"
    suffix = "_pm" if (now_cst.hour >= 12 and mode == "daily") else ""
    return os.path.join(DATA_DIR, f"{prefix}_{today_str}{suffix}.json")


class FingerprintStore:
    def __init__(self, mode: str, dry_run: bool = False):
        assert mode in ("daily", "weekly")
        self.mode = mode
        self.dry_run = dry_run
        self.fingerprint_file = DAILY_FINGERPRINT_FILE if mode == "daily" else WEEKLY_FINGERPRINT_FILE
        self.ttl_days = FINGERPRINT_DAILY_TTL_DAYS if mode == "daily" else FINGERPRINT_WEEKLY_TTL_DAYS
        self.fingerprints: dict = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.fingerprint_file):
            try:
                with open(self.fingerprint_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _save(self):
        if self.dry_run:
            return
        try:
            with open(self.fingerprint_file, "w", encoding="utf-8") as f:
                json.dump(self.fingerprints, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[hotspot_engine] 保存指纹库失败: {e}")

    @staticmethod
    def make_fingerprint(title: str, source: str, url: str = "") -> str:
        norm_title = re.sub(r"\s+", " ", title.strip().lower())[:80]
        domain = ""
        if url:
            try:
                domain = urlparse(url).netloc.replace("www.", "")
            except Exception:
                pass
        raw = f"{norm_title}|{source}|{domain}"
        return hashlib.md5(raw.encode("utf-8")).hexdigest()

    def mark_seen(self, fingerprint: str, title: str, source: str):
        now = datetime.now(CST).replace(tzinfo=None).isoformat()
        if fingerprint in self.fingerprints:
            self.fingerprints[fingerprint]["seen_count"] += 1
            self.fingerprints[fingerprint]["last_seen"] = now
        else:
            self.fingerprints[fingerprint] = {
                "title": title[:120],
                "source": source,
                "seen_count": 1,
                "first_seen": now,
                "last_seen": now,
            }

    def flush(self):
        self._save()

    def should_exclude(self, fingerprint: str, source: str = "") -> bool:
        if fingerprint not in self.fingerprints:
            return False
        seen = self.fingerprints[fingerprint].get("seen_count", 1)
        if self.mode == "daily":
            is_hq = any(hq.lower() in source.lower() for hq in HIGH_QUALITY_SOURCES) if source else False
            threshold = HIGH_QUALITY_EXCLUDE_THRESHOLD if is_hq else DEFAULT_EXCLUDE_THRESHOLD
            return seen >= threshold
        return seen >= 2

    def cleanup_expired(self) -> int:
        now = datetime.now()
        cutoff = now - timedelta(days=self.ttl_days)
        to_delete = []
        for fp, record in self.fingerprints.items():
            try:
                ls_str = record.get("last_seen", "")
                if ls_str:
                    ls_dt = datetime.fromisoformat(ls_str.replace("Z", ""))
                    if ls_dt.tzinfo:
                        ls_dt = ls_dt.replace(tzinfo=None)
                    if ls_dt < cutoff:
                        to_delete.append(fp)
            except Exception:
                to_delete.append(fp)
        for fp in to_delete:
            del self.fingerprints[fp]
        if to_delete:
            self._save()
        return len(to_delete)


class SourceCollector:
    def __init__(self, fingerprint_store: FingerprintStore, mode: str = "daily", dry_run: bool = False):
        self.fp = fingerprint_store
        self.mode = mode
        self.dry_run = dry_run
        self.collected: List[Dict] = []
        self.speech_items: List[Dict] = []
        self.unknown_sources: List[Dict] = []
        self.excluded_count = 0
        self.capped_count = 0

    def _add_result(
        self,
        title: str,
        source: str,
        url: str,
        snippet: str,
        platform: str,
        tags: list,
        platform_rating: str = "B",
        source_type: str = "web",
        source_quality: str = "B",
        relevance_hint: str = "",
        published_at: str = "",
        published_cst: str = "",
        clock_track: str = "24h_pulse",
        extra: Optional[Dict] = None,
    ):
        fp = FingerprintStore.make_fingerprint(title, source, url)
        if self.fp.should_exclude(fp, source):
            self.excluded_count += 1
            return
        if len(self.collected) >= MAX_DAILY_ITEMS:
            self.capped_count += 1
            return

        self.fp.mark_seen(fp, title, source)
        seen_count = self.fp.fingerprints[fp]["seen_count"]

        if not relevance_hint:
            ai_kws = [
                "ai", "llm", "gpt", "agent", "大模型", "人工智能", "chatgpt", "openai",
                "claude", "anthropic", "deepseek", "qwen", "gemini", "模型", "算法", "算力",
                "自动化", "裁员", "转型", "自由职业", "副业", "创业", "个人品牌", "知识付费",
                "超级个体", "一人公司", "周期", "泡沫", "债务", "harari", "dalio", "赫拉利", "达利欧",
            ]
            tl = title.lower()
            matched = [kw for kw in ai_kws if kw.lower() in tl]
            if matched:
                relevance_hint = f"命中关键词: {', '.join(matched[:4])}"

        if published_at and not published_cst:
            published_cst = _iso_to_cst_str(published_at)

        item = {
            "fingerprint": fp,
            "title": title,
            "source": source,
            "url": url,
            "snippet": snippet[:420] if snippet else "",
            "platform": platform,
            "platform_rating": platform_rating,
            "source_type": source_type,
            "source_quality": source_quality,
            "clock_track": clock_track,
            "published_at": published_at,
            "published_cst": published_cst or f"采集锚点 {datetime.now(CST).strftime('%m/%d %H:%M')} CST",
            "relevance_hint": relevance_hint,
            "tags": tags,
            "is_repeat": seen_count > 1,
            "repeat_count": seen_count - 1,
            "lifecycle_stage": "rising" if seen_count >= 2 else "new",
            "first_seen": self.fp.fingerprints.get(fp, {}).get("first_seen", ""),
            "collected_at": datetime.now(CST).isoformat(),
        }
        if extra:
            item.update(extra)
        self.collected.append(item)

    def _try_web(self, url: str, timeout: int = 12, headers: dict = None, verify_ssl: bool = True) -> Optional[str]:
        default_headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
            ),
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip",
        }
        if headers:
            default_headers.update(headers)
        ctx = ssl.create_default_context()
        if not verify_ssl:
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers=default_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw = resp.read()
                if resp.info().get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
                    try:
                        raw = gzip.decompress(raw)
                    except Exception:
                        pass
                return raw.decode("utf-8", errors="replace")
        except Exception:
            return None

    # ---------- S 级快讯与深度雷达 ----------

    def collect_aihot(self):
        """AI HOT v1 REST API（精选 selected + 全量高分补充，完整保留 publishedAt）"""
        api_config_path = os.path.join(CONFIG_DIR, "aihot_api_v1.json")
        endpoint = "https://aihot.news/api/v1/items"
        ua = "aihot-api/2.0.0 aihot-skill"
        window = "24h" if self.mode == "daily" else "7d"
        if os.path.exists(api_config_path):
            try:
                with open(api_config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    endpoint = cfg.get("endpoint", endpoint)
                    ua = cfg.get("headers", {}).get("User-Agent", ua)
            except Exception:
                pass

        seen_ids = set()
        got_any = False
        for query_mode, limit in [("selected", 30), ("all", 35)]:
            url = f"{endpoint}?mode={query_mode}&window={window}&limit={limit}"
            html = self._try_web(url, timeout=12, headers={"User-Agent": ua}, verify_ssl=False)
            if not html:
                continue
            try:
                data = json.loads(html)
                items = data.get("items", [])
                for item in items:
                    iid = item.get("id") or item.get("title", "")
                    if iid in seen_ids:
                        continue
                    score = item.get("score", 0) or 0
                    if query_mode == "all" and score < 65:
                        continue
                    seen_ids.add(iid)
                    got_any = True
                    title = item.get("title", "")
                    orig_title = item.get("originalTitle", "")
                    full_title = f"{orig_title}（{title}）" if orig_title and orig_title != title else title
                    summary = item.get("summary", "")
                    links = item.get("links", {})
                    orig_url = links.get("original", links.get("aihot", "https://aihot.news"))
                    source_info = item.get("source", {}).get("name", "AI HOT")
                    pub_date = item.get("publishedAt", "")
                    category = item.get("category", "ai-products")
                    badge = "精选" if item.get("selected") or query_mode == "selected" else f"高分({score})"

                    self._add_result(
                        title=full_title[:160],
                        source=f"AI HOT: {source_info}",
                        url=orig_url,
                        snippet=f"【{category}·{badge}】{summary}",
                        platform="aihot",
                        tags=["AI行业资讯", "中国AI圈", "S级聚合"],
                        platform_rating="S",
                        source_quality="A",
                        relevance_hint=f"AIHOT {badge}({category})",
                        published_at=pub_date,
                        clock_track="24h_pulse",
                    )
            except Exception:
                continue

        if not got_any:
            self.unknown_sources.append({
                "source": "AI HOT (aihot.news)",
                "method": "REST API v1",
                "status": "无法连接或返回异常",
                "suggestion": "使用 Antigravity 原生 search_web 检索中文 AI 最新动态",
            })

    def collect_speech_and_thinker_radar(self):
        """
        调用 speech_radar.py 并发扫描 30+ 名人演讲频道（Harari / Dalio / Dwarkesh / Lex / WEF / TED）、
        深度 Substack 与中文商业播客（张小珺 / 十字路口 / 硅谷101）。
        """
        try:
            import speech_radar  # type: ignore

            radar_days = 7 if self.mode == "daily" else 14
            res = speech_radar.run_radar_scan(days=radar_days, vip_only=False, mark_seen=not self.dry_run)
            items = res.get("items", [])
            self.speech_items = items[:25]

            for it in items[:28]:
                age_h = it.get("age_hours", 999)
                # 24h 内发布的深度对谈/长文同时具备快讯属性；其余走 7d_speech_radar 轨道
                track = "24h_pulse" if age_h <= 24.0 else "7d_speech_radar"
                vip_str = f"VIP:{','.join(it['matched_thinkers'])} " if it.get("vip_hit") else ""
                struct_str = f"推荐结构:{','.join(it['recommended_structures'][:2])}" if it.get("recommended_structures") else ""
                hint = (vip_str + struct_str).strip() or f"{radar_days}d思想与演讲雷达"

                self._add_result(
                    title=it["title"][:150],
                    source=it["source"],
                    url=it["url"],
                    snippet=it.get("snippet", ""),
                    platform="speech_radar",
                    tags=it.get("tags", ["名人演讲", "深度对谈"]),
                    platform_rating="S" if it.get("tier") == "S" else "A",
                    source_type=it.get("medium", "speech"),
                    source_quality="A",
                    relevance_hint=hint,
                    published_at=it.get("published_at", ""),
                    published_cst=it.get("published_cst", ""),
                    clock_track=track,
                    extra={
                        "vip_hit": it.get("vip_hit", False),
                        "matched_thinkers": it.get("matched_thinkers", []),
                        "recommended_structures": it.get("recommended_structures", []),
                        "transcript_cmd": it.get("transcript_cmd", ""),
                        "is_new_to_radar": it.get("is_new_to_radar", True),
                    },
                )
        except Exception as e:
            self.unknown_sources.append({
                "source": "名人演讲与播客雷达 (speech_radar)",
                "method": "YouTube Atom + RSS + Podcast API",
                "status": f"模块调用异常: {str(e)[:60]}",
                "suggestion": "单独运行 python3 skills/hotspot-research/scripts/speech_radar.py scan",
            })

    def collect_jina_watch_pages(self):
        """对无标准 RSS 的关键官网专栏（Anthropic Research / Dario Amodei / Harari / Oaktree Howard Marks 等）并发巡检"""
        reg_path = os.path.join(CONFIG_DIR, "sources_registry.json")
        pages = [
            ("Anthropic Research", "https://www.anthropic.com/research"),
            ("Dario Amodei Essays", "https://darioamodei.com/"),
            ("Yuval Noah Harari Site", "https://www.ynharari.com/"),
            ("Howard Marks Oaktree", "https://www.oaktreecapital.com/insights"),
            ("Sam Altman Blog", "https://blog.samaltman.com/"),
            ("Karpathy Bear Blog", "https://karpathy.bearblog.dev/blog/"),
        ]
        if os.path.exists(reg_path):
            try:
                with open(reg_path, "r", encoding="utf-8") as f:
                    reg = json.load(f)
                    if reg.get("jina_watch_pages"):
                        pages = [(p["name"], p["url"]) for p in reg["jina_watch_pages"]]
            except Exception:
                pass

        def _fetch_one(pair):
            name, target_url = pair
            md_text = self._try_web(
                f"https://r.jina.ai/{target_url}",
                timeout=12,
                headers={"Accept": "text/markdown", "User-Agent": "Mozilla/5.0"},
                verify_ssl=False,
            )
            return name, target_url, md_text

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            for name, target_url, md_text in pool.map(_fetch_one, pages):
                if not md_text or len(md_text) < 150:
                    self.unknown_sources.append({
                        "source": name,
                        "method": "Jina Reader",
                        "status": "获取超时或过短",
                        "suggestion": f"通过 search_web 查询 {name} 近期发文",
                    })
                    continue
                lines = [l.strip() for l in md_text.splitlines() if l.strip()]
                snippet = " ".join(lines[:7])[:280]
                title_cand = ""
                for line in lines[:15]:
                    if line.startswith("#") or line.startswith("Title:"):
                        clean = re.sub(r"^(#+|Title:)\s*", "", line).strip()
                        if len(clean) > 5 and clean.lower() != name.lower():
                            title_cand = clean
                            break
                if not title_cand:
                    title_cand = f"{name} 专栏动态巡检"
                self._add_result(
                    title=f"{name}: {title_cand}"[:130],
                    source=name,
                    url=target_url,
                    snippet=snippet,
                    platform="blog",
                    tags=["官方专栏", "S级核心"],
                    platform_rating="S",
                    source_quality="A",
                    relevance_hint=f"官网专栏直读({name})",
                    clock_track="7d_speech_radar",
                )

    # ---------- A 级技术工程与海内外社区源 ----------

    def collect_hackernews(self):
        """HackerNews Top Stories（并发获取 + 精确 Unix 秒级时间戳转换）"""
        html = self._try_web("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=10, verify_ssl=False)
        if not html:
            self.unknown_sources.append({
                "source": "HackerNews",
                "method": "Firebase API",
                "status": "无法获取 topstories",
                "suggestion": "使用 search_web 检索 news.ycombinator.com 热门",
            })
            return
        try:
            story_ids = json.loads(html)[:25]

            def _get_story(sid):
                s_txt = self._try_web(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=6, verify_ssl=False)
                return json.loads(s_txt) if s_txt else None

            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                stories = [s for s in pool.map(_get_story, story_ids) if s]

            for story in stories:
                title = story.get("title", "")
                sid = story.get("id", "")
                url = story.get("url", f"https://news.ycombinator.com/item?id={sid}")
                score = story.get("score", 0)
                comments = story.get("descendants", 0)
                unix_ts = story.get("time")
                pub_iso, pub_cst = "", ""
                if unix_ts:
                    dt = datetime.fromtimestamp(unix_ts, tz=CST)
                    pub_iso = dt.isoformat()
                    pub_cst = dt.strftime("%Y-%m-%d %H:%M CST")
                if title and score >= 15:
                    self._add_result(
                        title=title[:140],
                        source="HackerNews",
                        url=url,
                        snippet=f"↑{score} 分 · {comments} 评 | HN: https://news.ycombinator.com/item?id={sid}",
                        platform="hackernews",
                        tags=["海外工程讨论", "技术前沿"],
                        platform_rating="A",
                        source_quality="A",
                        published_at=pub_iso,
                        published_cst=pub_cst,
                        clock_track="24h_pulse",
                    )
        except Exception as e:
            self.unknown_sources.append({
                "source": "HackerNews",
                "method": "JSON解析",
                "status": f"解析异常: {str(e)[:50]}",
                "suggestion": "重试获取",
            })

    def collect_github_ai_trending(self):
        """GitHub 近 48h 活跃高星 AI / Agent / 工程验证仓库雷达"""
        since_date = (datetime.now(CST) - timedelta(days=14)).strftime("%Y-%m-%d")
        pushed_date = (datetime.now(CST) - timedelta(days=2)).strftime("%Y-%m-%d")
        q = urllib.parse.quote(f"created:>{since_date} pushed:>{pushed_date} stars:>150 (agent OR llm OR mcp OR ai OR eval)")
        url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=10"
        txt = self._try_web(url, timeout=10, headers={"Accept": "application/vnd.github+json"}, verify_ssl=False)
        if not txt:
            return
        try:
            data = json.loads(txt)
            for repo in data.get("items", [])[:8]:
                full_name = repo.get("full_name", "")
                stars = repo.get("stargazers_count", 0)
                desc = repo.get("description") or ""
                html_url = repo.get("html_url", "")
                pushed = repo.get("pushed_at", "")
                self._add_result(
                    title=f"{full_name} ({stars:,}⭐): {desc}"[:140],
                    source="GitHub AI Trending",
                    url=html_url,
                    snippet=f"⭐ {stars:,} Stars | 语言: {repo.get('language') or 'Multi'} | {desc}",
                    platform="github",
                    tags=["开源工具链", "超级个体装备"],
                    platform_rating="A",
                    source_quality="A",
                    relevance_hint="近14天高增速开源工具",
                    published_at=pushed,
                    clock_track="24h_pulse",
                )
        except Exception:
            pass

    def collect_weibo_hot(self):
        """微博热搜 — 带 Referer 避开反爬"""
        html = self._try_web(
            "https://weibo.com/ajax/side/hotSearch",
            timeout=10,
            headers={"Referer": "https://weibo.com/"},
            verify_ssl=False,
        )
        if not html:
            self.unknown_sources.append({
                "source": "微博热搜(API)",
                "method": "JSON API",
                "status": "反爬拦截或超时",
                "suggestion": "使用 search_web 查询微博当日 AI/职场热议话题",
            })
            return
        try:
            data = json.loads(html)
            items = data.get("data", {}).get("realtime", [])
            for item in items[:20]:
                word = item.get("word", "").strip()
                if len(word) > 3:
                    self._add_result(
                        title=word[:80],
                        source="微博热搜",
                        url=f"https://s.weibo.com/weibo?q={urllib.parse.quote('#' + word + '#')}",
                        snippet=f"微博实时热搜: {word} (热度: {item.get('raw_hot', 'N/A')})",
                        platform="weibo",
                        tags=["微博热搜", "国内情绪场"],
                        platform_rating="A",
                        source_quality="B",
                        clock_track="24h_pulse",
                    )
        except Exception as e:
            self.unknown_sources.append({
                "source": "微博热搜",
                "method": "JSON解析",
                "status": f"解析失败: {str(e)[:50]}",
                "suggestion": "检查接口格式",
            })

    def collect_bilibili_hot(self):
        """B站科技区与全站综合热门（已修复旧版提前 return 漏采 Bug）"""
        endpoints = [
            ("B站科技区", "https://api.bilibili.com/x/web-interface/ranking/v2?rid=36&type=all"),
            ("B站全站热门", "https://api.bilibili.com/x/web-interface/popular?ps=12&pn=1"),
        ]
        got_any = False
        for source_name, api_url in endpoints:
            api_html = self._try_web(api_url, timeout=10, headers={"Referer": "https://www.bilibili.com/"}, verify_ssl=False)
            if not api_html:
                continue
            try:
                data = json.loads(api_html)
                if data.get("code") == 0:
                    items = data.get("data", {}).get("list", [])
                    for item in items[:8]:
                        title = item.get("title", "")
                        bvid = item.get("bvid", "")
                        pub_ts = item.get("pubdate")
                        pub_iso = datetime.fromtimestamp(pub_ts, tz=CST).isoformat() if pub_ts else ""
                        got_any = True
                        self._add_result(
                            title=title[:90],
                            source=source_name,
                            url=f"https://www.bilibili.com/video/{bvid}",
                            snippet=(
                                f"播放:{item.get('stat', {}).get('view', '?')} "
                                f"弹幕:{item.get('stat', {}).get('danmaku', '?')} | "
                                f"UP主:{item.get('owner', {}).get('name', '')}"
                            ),
                            platform="bilibili",
                            tags=["B站热门", "视频生态"],
                            platform_rating="A",
                            source_quality="B",
                            published_at=pub_iso,
                            clock_track="24h_pulse",
                        )
            except Exception:
                continue
        if not got_any:
            self.unknown_sources.append({
                "source": "B站热门",
                "method": "API",
                "status": "API访问受限或超时",
                "suggestion": "通过 search_web 检索 bilibili 热门科技话题",
            })

    def collect_baidu_hot(self):
        """百度热搜实时榜"""
        html = self._try_web("https://top.baidu.com/board?tab=realtime", timeout=10, verify_ssl=False)
        if not html:
            self.unknown_sources.append({
                "source": "百度热搜",
                "method": "HTTP直连",
                "status": "无法访问",
                "suggestion": "检查网络连接",
            })
            return
        count = 0
        for match in re.finditer(r'"word":"([^"]+)"', html):
            word = match.group(1)
            if count >= 18:
                break
            if len(word) > 4 and not word.startswith("百度"):
                count += 1
                relevance = ""
                if any(
                    kw in word.lower()
                    for kw in [
                        "ai", "模型", "裁员", "转型", "创业", "就业", "35", "chatgpt",
                        "人工智能", "芯片", "算力", "科技", "失业", "副业", "机器人", "智能",
                    ]
                ):
                    relevance = "命中大众情绪/科技关键词"
                self._add_result(
                    title=word[:80],
                    source="百度热搜",
                    url="https://top.baidu.com/board?tab=realtime",
                    snippet=f"百度热搜: {word}",
                    platform="baidu",
                    tags=["百度热搜"],
                    platform_rating="B",
                    source_quality="C",
                    relevance_hint=relevance,
                    clock_track="24h_pulse",
                )

    def collect_sogou_weixin(self):
        """搜狗微信搜索赛道关键词"""
        keywords = ["AI大模型", "超级个体", "一人公司"]
        for kw in keywords:
            encoded_kw = urllib.parse.quote(kw)
            url = f"https://weixin.sogou.com/weixin?type=2&query={encoded_kw}&ie=utf8"
            html = self._try_web(url, timeout=8, verify_ssl=False)
            if not html:
                continue
            for match in re.finditer(r'<h3[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?</h3>', html, re.DOTALL):
                link, title_raw = match.group(1), match.group(2)
                title = re.sub(r"<[^>]+>", "", title_raw).strip()
                if len(title) > 8:
                    self._add_result(
                        title=title[:90],
                        source=f"微信文章({kw})",
                        url=link if link.startswith("http") else f"https://weixin.sogou.com{link}",
                        snippet=f"微信公众号热文: {title}",
                        platform="weixin",
                        tags=["微信生态", "国内深度"],
                        platform_rating="B",
                        source_quality="B",
                        relevance_hint=f"微信公众号({kw})",
                        clock_track="24h_pulse",
                    )
                    break

    def collect_reddit_hot(self):
        """Reddit 社区探讨（带 Cloudflare 降级说明）"""
        html = self._try_web(
            "https://www.reddit.com/r/singularity/hot.json?limit=5",
            timeout=8,
            headers={"User-Agent": "macOS:hotspot-research:v3.0 (by /u/researcher)"},
            verify_ssl=False,
        )
        if not html or "<body" in html:
            self.unknown_sources.append({
                "source": "Reddit (r/singularity, r/LocalLLaMA, r/solopreneur)",
                "method": "JSON API",
                "status": "Cloudflare 403 拦截",
                "suggestion": "使用 Antigravity 原生 search_web(domain='reddit.com') 检索社区真实讨论",
            })
            return
        try:
            data = json.loads(html)
            for post in data.get("data", {}).get("children", [])[:5]:
                pdata = post.get("data", {})
                title = pdata.get("title", "")
                created = pdata.get("created_utc")
                pub_iso = datetime.fromtimestamp(created, tz=CST).isoformat() if created else ""
                if title:
                    self._add_result(
                        title=title[:130],
                        source="Reddit r/singularity",
                        url=f"https://reddit.com{pdata.get('permalink', '')}",
                        snippet=f"Score: {pdata.get('score', 0)} | {title}",
                        platform="reddit",
                        tags=["海外社区", "极客热议"],
                        platform_rating="A",
                        source_quality="A",
                        published_at=pub_iso,
                        clock_track="24h_pulse",
                    )
        except Exception:
            pass

    def run_collection(self) -> List[Dict]:
        collectors = [
            self.collect_aihot,                     # S级: 中国与全球 AI 精选 (24h/7d)
            self.collect_speech_and_thinker_radar,  # S级: 名人关键演讲、宏观思想家与深度播客雷达 (7d/14d)
            self.collect_jina_watch_pages,          # S级: 官方研究页与备忘录专栏
            self.collect_hackernews,                # A级: HackerNews (精确时间戳)
            self.collect_github_ai_trending,        # A级: GitHub 高增速 AI/Agent 开源仓
            self.collect_weibo_hot,                 # A级: 微博热搜
            self.collect_bilibili_hot,              # A级: B站科技区+全站热门
            self.collect_baidu_hot,                 # B级: 百度热搜
            self.collect_sogou_weixin,              # B级: 微信公众号
            self.collect_reddit_hot,                # A级: Reddit (或记录受限降级)
        ]
        for collector in collectors:
            try:
                collector()
                if len(self.collected) >= MAX_DAILY_ITEMS:
                    print(f"[hotspot_engine] 已达单次采集上限 {MAX_DAILY_ITEMS} 条")
                    break
            except Exception as e:
                print(f"[hotspot_engine] ⚠️ 采集器 {collector.__name__} 异常: {e}")
        self.fp.flush()
        return self.collected


def generate_markdown_report(collected: list, mode: str, unknown_sources: list, dedup_stats: dict = None) -> str:
    now = datetime.now(CST).strftime("%Y-%m-%d %H:%M")
    mode_label = "每日" if mode == "daily" else "每周"

    pulse_24h = [i for i in collected if i.get("clock_track") == "24h_pulse"]
    speech_7d = [i for i in collected if i.get("clock_track") == "7d_speech_radar"]

    lines = [
        f"# 🔥 AI×超级个体 全景热点采集原始底表 ({mode_label} · v3.0 双时钟引擎)",
        f"> 报告生成时间：{now} CST",
        f"> 采集引擎：`scripts/hotspot_engine.py` (v3.0 Dual-Clock: 24h 快讯脉冲 + 7d 名人演讲雷达)",
        f"> 采集统计：总计 **{len(collected)}** 条（24h 快讯轨 `{len(pulse_24h)}` 条 · 7d 演讲与思想轨 `{len(speech_7d)}` 条） · 覆盖信息源 `{len(set(item['source'] for item in collected))}` 个",
    ]
    if dedup_stats:
        lines.append(
            f"> 去重统计：指纹库 `{dedup_stats.get('total_fingerprints', 0)}` 条 · "
            f"跨日持续发酵 `{dedup_stats.get('rising_items', 0)}` 条 · "
            f"去重过滤 `{dedup_stats.get('excluded_by_dedup', 0)}` 条"
        )
    lines.append("> ⚠️ 说明：本文件为自动化采集引擎生成的原始结构化底表；Agent 需继续执行三关审核、逐字稿按需精读与深度策略撰写，产出 9 章节 SOUL 标准策略终稿。")
    lines.append("")

    # ---- 板块 1：S 级 24h 快讯核心信号 ----
    s_pulse = [i for i in pulse_24h if i.get("platform_rating") == "S"]
    lines.append("---")
    lines.append("## 🌟 S 级核心信号（24h 快讯脉冲轨）")
    lines.append("")
    if s_pulse:
        for idx, item in enumerate(s_pulse[:25], 1):
            lines.append(f"### {idx}. {item['title']}")
            lines.append(f"- **发布时间**：`{item.get('published_cst', '')}` | **来源**：{item['source']} | **链接**：[{item['url']}]({item['url']})")
            if item.get("snippet"):
                lines.append(f"- **摘要**：{item['snippet']}")
            if item.get("relevance_hint"):
                lines.append(f"- **线索**：`{item['relevance_hint']}`")
            lines.append("")
    else:
        lines.append("> 本轮暂未采集到 S 级 24h 快讯信号。\n")

    # ---- 板块 2：7d 名人关键演讲与深度思想雷达 ----
    lines.append("---")
    lines.append("## 🎤 名人关键演讲与深度思想雷达（7d 滚动窗口 · 赫拉利/达利欧/顶级播客/专栏）")
    lines.append("")
    if speech_7d:
        for idx, item in enumerate(speech_7d[:20], 1):
            new_badge = "🆕 " if item.get("is_new_to_radar", True) else ""
            vip_badge = f" · 🎯 `{' / '.join(item['matched_thinkers'])}`" if item.get("vip_hit") else ""
            lines.append(f"### {idx}. {new_badge}{item['title']}{vip_badge}")
            lines.append(f"- **首发时间**：`{item.get('published_cst', '')}` | **来源**：{item['source']} | **链接**：[{item['url']}]({item['url']})")
            if item.get("snippet"):
                lines.append(f"- **内容概览**：{item['snippet']}")
            if item.get("recommended_structures"):
                lines.append(f"- **适配阿卷结构**：`{' | '.join(item['recommended_structures'])}`")
            if item.get("transcript_cmd"):
                lines.append(f"- **一键逐字稿切片命令**：`{item['transcript_cmd']}`")
            lines.append("")
    else:
        lines.append("> 本窗口暂无新增名人演讲或深度对谈。\n")

    # ---- 板块 3：各平台热点总览 ----
    lines.append("---")
    lines.append("## 📊 平台热点总览（工程、开源与国内情绪场）")
    lines.append("")
    by_platform: Dict[str, List[Dict]] = {}
    for item in pulse_24h:
        p = item.get("platform", "other")
        if p in ("aihot",):
            continue
        by_platform.setdefault(p, []).append(item)

    for p_name, p_items in by_platform.items():
        lines.append(f"### 📍 平台：{p_name.upper()} ({len(p_items)} 条)")
        for item in p_items[:10]:
            repeat_tag = f" `[持续发酵 +{item['repeat_count']}]`" if item.get("is_repeat") else ""
            lines.append(f"- **{item['title']}**{repeat_tag} (`{item.get('published_cst', '')}`)")
            lines.append(f"  - 来源: {item['source']} | 📎 {item['url']}")
            if item.get("snippet"):
                lines.append(f"  - 📝 {item['snippet'][:180]}")
        lines.append("")

    # ---- 板块 4：受限信息源附录 ----
    lines.append("---")
    lines.append("## ⚠️ 附录：受限信息源及 Antigravity 降级方案")
    lines.append("")
    lines.append("| 信息源 | 采集状态 | Antigravity 工具链替代方案 |")
    lines.append("|--------|---------|---------------------------|")
    seen_unknown = set()
    for s in unknown_sources:
        k = s["source"]
        if k not in seen_unknown:
            seen_unknown.add(k)
            lines.append(f"| {s['source']} | {s.get('status', '受限')} | {s.get('suggestion', '')} |")
    lines.append("")
    lines.append("---")
    lines.append(f"*原始采集底表由 Antigravity 热点双时钟引擎 v3.0 自动生成 · {now} CST*")
    return "\n".join(lines)


def export_collected_json(collected: list, mode: str, speech_items: list) -> str:
    data = {
        "metadata": {
            "engine_version": "3.0.0",
            "generated_at": datetime.now(CST).isoformat(),
            "mode": mode,
            "total_count": len(collected),
            "pulse_24h_count": sum(1 for x in collected if x.get("clock_track") == "24h_pulse"),
            "speech_7d_count": sum(1 for x in collected if x.get("clock_track") == "7d_speech_radar"),
            "project_root": PROJECT_ROOT,
        },
        "items": collected,
        "speech_radar_highlights": speech_items[:20],
    }
    data_file = get_dated_data_path(mode)
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data_file


def main() -> int:
    parser = argparse.ArgumentParser(description="全景热点与名人演讲双时钟采集引擎 v3.0")
    parser.add_argument("mode", nargs="?", default="daily", choices=["daily", "weekly"], help="daily 或 weekly")
    parser.add_argument("--dry-run", action="store_true", help="仅测试采集与打印统计，不写入正式报告或修改软链接")
    args = parser.parse_args()

    mode = args.mode
    print(f"[hotspot_engine v3.0] 启动 {mode} 双时钟采集模式 (dry_run={args.dry_run})...")
    print(f"[hotspot_engine v3.0] 工作区根目录: {PROJECT_ROOT}")

    fp_store = FingerprintStore(mode=mode, dry_run=args.dry_run)
    expired = fp_store.cleanup_expired()
    if expired:
        print(f"[hotspot_engine v3.0] 清理了 {expired} 条过期指纹")

    collector = SourceCollector(fp_store, mode=mode, dry_run=args.dry_run)
    results = collector.run_collection()

    pulse_n = sum(1 for r in results if r.get("clock_track") == "24h_pulse")
    speech_n = sum(1 for r in results if r.get("clock_track") == "7d_speech_radar")
    print(f"[hotspot_engine v3.0] 采集完成：共 {len(results)} 条（24h快讯 {pulse_n} 条 + 7d演讲/思想雷达 {speech_n} 条）")

    dedup_stats = {
        "total_fingerprints": len(fp_store.fingerprints),
        "excluded_by_dedup": collector.excluded_count,
        "capped_by_limit": collector.capped_count,
        "marked_repeats": sum(1 for r in results if r.get("is_repeat")),
        "rising_items": sum(1 for r in results if r.get("lifecycle_stage") == "rising"),
    }

    report_content = generate_markdown_report(results, mode, collector.unknown_sources, dedup_stats)

    if args.dry_run:
        preview_path = os.path.join(DATA_DIR, "_dry_run_preview.md")
        with open(preview_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        print(f"[hotspot_engine v3.0] Dry-run 预览已写入: {preview_path} ({len(report_content):,} chars)")
        return 0

    report_path = get_dated_report_path(mode, allow_rename=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"[hotspot_engine v3.0] 原始底表报告已保存: {report_path}")

    latest_link = DAILY_REPORT_LATEST if mode == "daily" else WEEKLY_REPORT_LATEST
    try:
        if os.path.exists(latest_link) or os.path.islink(latest_link):
            os.remove(latest_link)
        os.symlink(os.path.basename(report_path), latest_link)
        print(f"[hotspot_engine v3.0] 软链接已更新: {latest_link} -> {os.path.basename(report_path)}")
    except Exception as e:
        print(f"[hotspot_engine v3.0] 更新软链接异常: {e}")

    json_path = export_collected_json(results, mode, collector.speech_items)
    latest_json = DAILY_DATA_LATEST if mode == "daily" else WEEKLY_DATA_LATEST
    try:
        if os.path.exists(latest_json) or os.path.islink(latest_json):
            os.remove(latest_json)
        os.symlink(os.path.basename(json_path), latest_json)
    except Exception:
        pass

    print(f"[hotspot_engine v3.0] 结构化 JSON 已导出: {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
