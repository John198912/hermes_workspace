#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
web_fetch.py — 级联式原文 Markdown 提取与元数据打捞工具 (v3.5 Antigravity 适配版)
================================================================================
升级亮点：
  1. 双级自动级联（Jina Reader 优先 ➔ 直连 DOM 正文清洗兜底），自动提取页面发布时间与标题。
  2. 支持 --save <filepath> 将长文完整落盘至话题目录 sources/ 下，向 stdout 输出高信噪比预览，
     防止数万字符长文直接灌入主上下文导致 Context Rot。
  3. 严格遵守安全与合规边界：内置 SSRF 内网地址拦截；若目标站点受反爬人机验证门禁拦截，
     立即返回退出码 4 并提示改用公开权威交叉信源，绝不尝试绕过人机验证。

用法:
  python3 skills/hotspot-topic-excavator/scripts/web_fetch.py <url> [--save path/to/source.md] [--max-length 12000]
"""

import argparse
import gzip
import html as html_lib
import ipaddress
import os
import re
import ssl
import sys
import urllib.request
import warnings
from pathlib import Path
from urllib.parse import urlparse

warnings.filterwarnings("ignore")

try:
    from bs4 import BeautifulSoup  # type: ignore
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.7,zh-CN;q=0.6,zh;q=0.5",
    "Accept-Encoding": "gzip",
}

CHALLENGE_MARKERS = [
    "just a moment...",
    "verifying you are human",
    "checking your browser before accessing",
    "cf-turnstile",
    "enable javascript and cookies to continue",
]


def is_safe_url(url: str):
    try:
        parsed = urlparse(url)
    except Exception:
        return False, "URL 解析失败"
    if parsed.scheme not in ("http", "https"):
        return False, f"不允许的协议: {parsed.scheme}"
    hostname = parsed.hostname
    if not hostname:
        return False, "无法解析主机名"
    if hostname in ("localhost", "metadata.google.internal"):
        return False, f"拒绝访问内部主机名: {hostname}"
    try:
        ip = ipaddress.ip_address(hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False, f"拒绝访问内部/保留地址: {hostname}"
    except ValueError:
        pass
    return True, ""


def is_challenge_gated(text: str) -> bool:
    lower = text.lower()
    if len(text) < 2500:
        for marker in CHALLENGE_MARKERS:
            if marker in lower:
                return True
    if "please wait..." in lower and len(text) < 800:
        return True
    return False


def _http_get(url: str, timeout: int = 20, extra_headers: dict = None, verify_ssl: bool = True):
    hdrs = dict(HEADERS)
    if extra_headers:
        hdrs.update(extra_headers)
    ctx = ssl.create_default_context()
    if not verify_ssl:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        raw = resp.read()
        if resp.info().get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            try:
                raw = gzip.decompress(raw)
            except Exception:
                pass
        return resp.status, raw.decode("utf-8", errors="replace")


def extract_meta_info(html_text: str):
    title = ""
    pub_date = ""
    m_title = re.search(r"<title[^>]*>(.*?)</title>", html_text, re.I | re.S)
    if m_title:
        title = html_lib.unescape(re.sub(r"\s+", " ", m_title.group(1))).strip()
    date_patterns = [
        r'property=["\']article:published_time["\'][^>]*content=["\']([^"\']+)["\']',
        r'content=["\']([^"\']+)["\'][^>]*property=["\']article:published_time["\']',
        r'name=["\'](?:pubdate|publishdate|date|dc\.date)["\'][^>]*content=["\']([^"\']+)["\']',
        r'"datePublished"\s*:\s*"([^"]+)"',
        r"<time[^>]*datetime=[\"']([^\"']+)[\"']",
    ]
    for pat in date_patterns:
        m = re.search(pat, html_text, re.I)
        if m:
            pub_date = m.group(1).strip()
            break
    return title, pub_date


def html_to_markdown_clean(html_content: str) -> str:
    if HAS_BS4:
        soup = BeautifulSoup(html_content, "html.parser")
        for tag in soup.find_all(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
            tag.decompose()
        selectors = [
            "article",
            '[class*="entry-content"]',
            '[class*="post-content"]',
            '[class*="article-body"]',
            '[class*="article_content"]',
            "main",
        ]
        target = None
        for sel in selectors:
            target = soup.select_one(sel)
            if target:
                break
        if not target:
            target = soup.body or soup
        lines = []
        for el in target.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote", "pre"]):
            txt = el.get_text(" ", strip=True)
            if not txt:
                continue
            if el.name.startswith("h"):
                lvl = int(el.name[1])
                lines.append(f"\n{'#' * lvl} {txt}\n")
            elif el.name == "li":
                lines.append(f"- {txt}")
            elif el.name == "blockquote":
                lines.append(f"> {txt}")
            elif el.name == "pre":
                lines.append(f"```\n{txt}\n```")
            else:
                lines.append(txt)
        return "\n\n".join(lines).strip()

    # 纯标准库高质量提取兜底（优先截取 <article> 或 <main>）
    body_match = re.search(r"<(article|main)[^>]*>(.*?)</\1>", html_content, re.I | re.S)
    chunk = body_match.group(2) if body_match else html_content
    chunk = re.sub(r"<(script|style|nav|footer|aside|noscript)[^>]*>.*?</\1>", "", chunk, flags=re.I | re.S)
    chunk = re.sub(r"<h([1-4])[^>]*>(.*?)</h\1>", lambda m: f"\n\n{'#' * int(m.group(1))} {re.sub(r'<[^>]+>', '', m.group(2)).strip()}\n\n", chunk, flags=re.I | re.S)
    chunk = re.sub(r"<li[^>]*>(.*?)</li>", lambda m: f"\n- {re.sub(r'<[^>]+>', ' ', m.group(1)).strip()}", chunk, flags=re.I | re.S)
    chunk = re.sub(r"<(p|div|br|blockquote)[^>]*>", "\n", chunk, flags=re.I)
    chunk = re.sub(r"<[^>]+>", " ", chunk)
    chunk = html_lib.unescape(chunk)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in chunk.splitlines()]
    compact = "\n".join(ln for ln in lines if ln)
    return compact


def fetch_cascade(url: str, mode: str = "auto", output_format: str = "markdown", insecure: bool = False):
    safe, reason = is_safe_url(url)
    if not safe:
        print(f"ERROR: URL 安全检查失败 - {reason}", file=sys.stderr)
        return 1, "", {}

    meta = {"url": url, "method": "", "title": "", "published_time": ""}

    # Stage 1: Jina Reader 优先（适合现代 SPA、Substack、新闻长文）
    if mode in ("auto", "jina") and output_format == "markdown":
        try:
            jina_url = f"https://r.jina.ai/{url}"
            status, jina_txt = _http_get(
                jina_url,
                timeout=18,
                extra_headers={"Accept": "text/markdown"},
                verify_ssl=False,
            )
            if status == 200 and jina_txt and len(jina_txt) >= 350 and not is_challenge_gated(jina_txt):
                meta["method"] = "jina_reader"
                for ln in jina_txt.splitlines()[:8]:
                    if ln.startswith("Title:"):
                        meta["title"] = ln.replace("Title:", "", 1).strip()
                    elif ln.startswith("Published Time:"):
                        meta["published_time"] = ln.replace("Published Time:", "", 1).strip()
                return 0, jina_txt, meta
        except Exception:
            pass

    # Stage 2: 标准 HTTP 直连 + DOM 正文提取
    try:
        status, raw_html = _http_get(url, timeout=22, verify_ssl=not insecure)
    except Exception:
        # 针对 macOS LibreSSL 偶发证书链不完整尝试一次宽松握手
        try:
            status, raw_html = _http_get(url, timeout=22, verify_ssl=False)
        except Exception as e:
            print(f"ERROR: 网络获取失败 - {e}", file=sys.stderr)
            return 2, "", meta

    if status != 200:
        print(f"ERROR: HTTP {status}", file=sys.stderr)
        return 2, "", meta

    if is_challenge_gated(raw_html):
        print(
            "BLOCKED: 目标页面受站点安全验证门禁限制，按合规准则停止抓取该页；请改用 search_web 检索权威媒体交叉报道或公开存档。",
            file=sys.stderr,
        )
        return 4, "", meta

    title, pub_date = extract_meta_info(raw_html)
    meta["method"] = "direct_http"
    meta["title"] = title
    meta["published_time"] = pub_date

    content = html_to_markdown_clean(raw_html) if output_format == "markdown" else raw_html
    if not content or len(content) < 80:
        print("WARNING: 提取正文过短，可能依赖纯客户端渲染", file=sys.stderr)
        return 3, "", meta

    header_block = f"Title: {title}\nURL Source: {url}\n"
    if pub_date:
        header_block += f"Published Time: {pub_date}\n"
    header_block += f"Extraction Method: {meta['method']}\n\n---\n\n"
    return 0, header_block + content, meta


def main():
    parser = argparse.ArgumentParser(description="级联式网页正文提取器 v3.5")
    parser.add_argument("url", help="目标 URL")
    parser.add_argument("--mode", choices=["auto", "jina", "direct"], default="auto", help="提取策略 (默认 auto: Jina -> Direct)")
    parser.add_argument("--output", "-o", choices=["markdown", "html"], default="markdown", help="输出格式")
    parser.add_argument("--max-length", "-m", type=int, default=15000, help="标准输出最大字符数（防止刷屏，默认 15000）")
    parser.add_argument("--save", "-s", default=None, help="将完整未截断正文保存到指定本地文件（如 sources/xxx.md）")
    parser.add_argument("--insecure", action="store_true", help="跳过 TLS 校验")

    args = parser.parse_args()
    code, full_text, meta = fetch_cascade(args.url, mode=args.mode, output_format=args.output, insecure=args.insecure)
    if code != 0:
        sys.exit(code)

    if args.save:
        save_path = Path(args.save)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(full_text, encoding="utf-8")
        print(f"[SAVED] Full content ({len(full_text):,} chars) -> {save_path}", file=sys.stderr)

    out_text = full_text
    if len(out_text) > args.max_length:
        out_text = (
            out_text[: args.max_length]
            + f"\n\n... [TRUNCATED AT {args.max_length:,} / {len(full_text):,} CHARS. "
            + (f"Use read_file on {args.save} for remaining lines]" if args.save else "Pass --save <file> to archive full text]")
        )

    print(out_text)


if __name__ == "__main__":
    main()
