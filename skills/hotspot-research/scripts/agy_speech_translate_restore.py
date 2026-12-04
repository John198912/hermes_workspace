# -*- coding: utf-8 -*-
"""
agy_speech_translate_restore.py — 演讲逐字稿全量中文精译 + `/video-deep-restore` 三件套编排引擎 (v3.1)
====================================================================================================
适用环境：Google Antigravity `run_workflow` 原生工作流引擎。
设计范式：
  - Context Engineering（防上下文腐化）：将数万词逐字稿按 ~1,500–1,800 英文词切块并行精译与 Fact-Extract（Map 阶段），
    主 Reduce 代理只读取结构化全片事实底稿并按需 `read_file` 精查原话，杜绝长演讲“虎头蛇尾”。
  - 确定性落盘与门禁：`_zh.md` 由 Python 校验时间窗 100% 覆盖与最小译长后确定性拼装写盘；
    `_restore.md` 经 `search_web` 联网事实核验后调用 `verify_restore_note.py` 完成确定性合规门禁。

调用示例（由主 Agent 调用 `run_workflow` 工具）：
  run_workflow(
      ScriptPath="/Users/jiang/Desktop/qoder_workspace/hotspot/skills/hotspot-research/scripts/agy_speech_translate_restore.py",
      Description="为演讲逐字稿生成全量中文精译版(_zh.md)与深度还原精炼版(_restore.md)",
      Args={
          "speech_files": ["reports/hotspot/speeches/2026-11-20_H43e72-2aAs.md"],
          "restore_mode": "full",
          "skip_existing": True,
          "published_map": {
              "H43e72-2aAs": {"published_at": "2026-11-19", "creator": "Yuval Noah Harari × Mustafa Suleyman"}
          }
      }
  )
"""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


CST = timezone(timedelta(hours=8))
PROJECT_ROOT = Path(WORKSPACES[0]).resolve() if WORKSPACES else Path.cwd().resolve()
SPEECH_DIR = PROJECT_ROOT / "reports" / "hotspot" / "speeches"
CACHE_DIR = SPEECH_DIR / ".extract_cache"
VERIFY_SCRIPT = Path("/Users/jiang/.gemini/config/skills/video-deep-restore/scripts/verify_restore_note.py")

RAW_SPEECH_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_([A-Za-z0-9_-]{11})\.md$")

# Args defaults
input_files: List[str] = args.get("speech_files") or []
phase_mode: str = args.get("phase_mode") or "map_only"  # "map_only" (默认) | "full_workflow"
restore_mode: str = args.get("restore_mode") or "full"
skip_existing: bool = True if args.get("skip_existing") is None else bool(args.get("skip_existing"))
published_map: Dict[str, Dict[str, str]] = dict(args.get("published_map") or {})
for entry in (args.get("published_entries") or []):
    if isinstance(entry, dict) and entry.get("video_id"):
        published_map[entry["video_id"]] = entry
model_translate: str = args.get("model_translate") or "flash"
model_restore: str = args.get("model_restore") or "inherit"
max_translate_concurrency: int = int(args.get("max_translate_concurrency") or 4)
chunk_max_segments: int = int(args.get("chunk_max_segments") or 5)
chunk_max_words: int = int(args.get("chunk_max_words") or 1750)


# ==============================================================================
# Schemas for Phase 1 (Map: Translate + Extract) and Phase 2 (Reduce: Deep Restore)
# ==============================================================================

CHUNK_MAP_SCHEMA = {
    "type": "object",
    "properties": {
        "translated_windows": {
            "type": "array",
            "description": "输入每个时间窗对应一条完整中文精译，顺序与数量必须与输入 100% 一致，绝不省略或概括。",
            "items": {
                "type": "object",
                "properties": {
                    "ts_range": {"type": "string", "description": "严格原样复制输入的 MM:SS-MM:SS 时间窗"},
                    "zh_text": {
                        "type": "string",
                        "description": "100% 忠实完整的中文精译。清理 [music]/um/uh 口癖与明显 ASR 错听，>> 换人标记改为换行或【另一方/主持/嘉宾】换人提示，关键英文术语首次出现括号附英文，绝不做摘要压缩。",
                    },
                },
                "required": ["ts_range", "zh_text"],
            },
        },
        "asr_fixes": {
            "type": "array",
            "items": {"type": "string"},
            "description": "本切片中识别并修正的语音转写(ASR)同音错词或专有名词纠偏，例如 'neural lease -> 神经隐语(neuralese)'",
        },
        "chunk_extract": {
            "type": "object",
            "properties": {
                "start_ts": {"type": "string"},
                "end_ts": {"type": "string"},
                "theme": {"type": "string", "description": "本切片涵盖的核心议题与叙事功能（1-2句）"},
                "speaker_exchanges": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "若为访谈/辩论，记录关键的 [主持/反方追问] -> [嘉宾回应/交锋] 节点（含时间码）",
                },
                "propositions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "本切片明确提出的主张、因果推理链与重要区分（含 [MM:SS]）",
                },
                "cases_and_data": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "本切片涉及的所有完整案例、类比故事、统计数字、百分比、年限、书名、论文或机构名（含 [MM:SS]）",
                },
                "verbatim_quotes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "ts": {"type": "string"},
                            "speaker": {"type": "string"},
                            "en": {"type": "string"},
                            "zh": {"type": "string"},
                        },
                        "required": ["ts", "speaker", "en", "zh"],
                    },
                    "description": "本切片最锋利、最有思想密度的 1-3 句中英对照原话金句",
                },
                "claims_to_factcheck": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "本切片最值得在外部联网核验的高风险统计数字、研究、书籍或政策引用",
                },
            },
            "required": ["start_ts", "end_ts", "theme", "propositions", "cases_and_data", "verbatim_quotes"],
        },
    },
    "required": ["translated_windows", "asr_fixes", "chunk_extract"],
}

RESTORE_RESULT_SCHEMA = {
    "type": "object",
    "properties": {
        "restore_path": {"type": "string"},
        "zh_path": {"type": "string"},
        "gate_summary": {"type": "string", "description": "verify_restore_note.py 最终输出汇总行，如 PASS=14 | WARN=0 | FAIL=0"},
        "one_line_thesis": {"type": "string"},
        "fact_checks": {
            "type": "array",
            "items": {"type": "string"},
            "description": "完成的联网事实核验清单与结论状态",
        },
    },
    "required": ["restore_path", "gate_summary", "one_line_thesis", "fact_checks"],
}


# ==============================================================================
# Deterministic Parsers & Assemblers (Stdlib Only)
# ==============================================================================

def discover_target_files(requested: List[str]) -> List[Path]:
    targets: List[Path] = []
    if requested:
        for item in requested:
            p = Path(item)
            abs_p = p if p.is_absolute() else (PROJECT_ROOT / p).resolve()
            if abs_p.exists() and RAW_SPEECH_RE.match(abs_p.name):
                targets.append(abs_p)
            else:
                log(f"[WARN] 跳过无效或非原始逐字稿路径: {item}")
        return targets

    if not SPEECH_DIR.exists():
        return targets
    for md in sorted(SPEECH_DIR.glob("*.md"), reverse=True):
        if RAW_SPEECH_RE.match(md.name):
            targets.append(md)
    return targets


def parse_speech_file(md_path: Path) -> Dict[str, Any]:
    text = md_path.read_text(encoding="utf-8")
    m_fn = RAW_SPEECH_RE.match(md_path.name)
    file_date = m_fn.group(1) if m_fn else datetime.now(CST).strftime("%Y-%m-%d")
    vid = m_fn.group(2) if m_fn else md_path.stem

    title_m = re.search(r"^#\s+.*?逐字稿弹药包[：:]\s*(.+)$", text, re.M)
    channel_m = re.search(r"^\-\s*\*\*频道/讲者\*\*[：:]\s*(.+)$", text, re.M)
    url_m = re.search(r"^\-\s*\*\*原始链接\*\*[：:]\s*(.+)$", text, re.M)
    lang_m = re.search(r"\*\*字幕语言\*\*[：:]\s*`([^`]+)`", text)
    dur_m = re.search(r"\*\*总时长\*\*[：:]\s*约\s*`(\d+)`\s*分钟", text)
    win_m = re.search(r"\*\*语义窗口数\*\*[：:]\s*`(\d+)`\s*段", text)
    ext_m = re.search(r"^\-\s*\*\*提取时间\*\*[：:]\s*`([^`]+)`", text, re.M)

    parts = text.split("## 📜 全量分段时间轴逐字稿")
    top_section = parts[0]
    full_section = parts[1] if len(parts) > 1 else ""

    top_windows = [
        {"rank": int(r), "ts_range": ts, "score": sc}
        for r, ts, sc in re.findall(r"^### \[(\d+)\] `([^`]+)` \(弹药密度分:\s*([^)]+)\)", top_section, re.M)
    ]
    segments = [
        {"ts_range": ts, "text": body.strip()}
        for ts, body in re.findall(r"^\*\*\[([^\]]+)\]\*\*\s+(.+)$", full_section, re.M)
    ]

    override = published_map.get(vid, {})
    return {
        "raw_path": md_path,
        "stem": md_path.stem,
        "file_date": file_date,
        "video_id": vid,
        "title": title_m.group(1).strip() if title_m else md_path.stem,
        "channel": channel_m.group(1).strip() if channel_m else "Unknown",
        "creator": override.get("creator") or (channel_m.group(1).strip() if channel_m else "Unknown"),
        "published_at": override.get("published_at") or "待核实（见原始链接或标注约近7日内）",
        "factcheck_hints": override.get("factcheck_hints") or "",
        "url": url_m.group(1).strip() if url_m else f"https://www.youtube.com/watch?v={vid}",
        "lang": lang_m.group(1).strip() if lang_m else "en",
        "duration_min": int(dur_m.group(1)) if dur_m else 0,
        "window_count": int(win_m.group(1)) if win_m else len(segments),
        "extracted_at": ext_m.group(1).strip() if ext_m else "",
        "top_windows": top_windows,
        "segments": segments,
        "total_words": sum(len(s["text"].split()) for s in segments),
    }


def make_chunks(segments: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    cur: List[Dict[str, str]] = []
    cur_words = 0

    for seg in segments:
        w = len(seg["text"].split())
        if cur and (len(cur) >= chunk_max_segments or cur_words + w > chunk_max_words):
            chunks.append({
                "index": len(chunks) + 1,
                "segments": cur,
                "words": cur_words,
                "start_ts": cur[0]["ts_range"].split("-")[0],
                "end_ts": cur[-1]["ts_range"].split("-")[-1],
            })
            cur = []
            cur_words = 0
        cur.append(seg)
        cur_words += w

    if cur:
        chunks.append({
            "index": len(chunks) + 1,
            "segments": cur,
            "words": cur_words,
            "start_ts": cur[0]["ts_range"].split("-")[0],
            "end_ts": cur[-1]["ts_range"].split("-")[-1],
        })
    return chunks


def _cjk_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def check_zh_file_valid(zh_path: Path, expected_segments: List[Dict[str, str]]) -> Tuple[bool, str]:
    if not zh_path.exists() or zh_path.stat().st_size < 2048:
        return False, "文件不存在或过小"
    txt = zh_path.read_text(encoding="utf-8")
    if "## 📜 全量分段时间轴逐字稿" not in txt:
        return False, "缺少全量时间轴板块"
    full_part = txt.split("## 📜 全量分段时间轴逐字稿", 1)[1]
    found_ts = set(re.findall(r"^\*\*\[([^\]]+)\]\*\*", full_part, re.M))
    exp_ts = {s["ts_range"] for s in expected_segments}
    missing = exp_ts - found_ts
    if missing:
        return False, f"缺失 {len(missing)} 个时间窗: {sorted(missing)[:3]}"
    return True, f"完整覆盖 {len(exp_ts)}/{len(exp_ts)} 段"


def check_restore_file_valid(restore_path: Path) -> Tuple[bool, str]:
    if not restore_path.exists() or restore_path.stat().st_size < 4000:
        return False, "文件不存在或小于 4KB"
    txt = restore_path.read_text(encoding="utf-8")
    if "restore_mode:" not in txt or "fidelity_level:" not in txt:
        return False, "缺少 YAML Frontmatter 关键字段"
    if not re.search(r"^##\s+一、.*档案", txt, re.M) or not re.search(r"^##\s+七、.*批判", txt, re.M):
        return False, "缺少必需章节"
    return True, f"有效 ({restore_path.stat().st_size:,}B)"


def build_zh_markdown(
    meta: Dict[str, Any],
    translated_map: Dict[str, str],
    asr_fixes: List[str],
    zh_path: Path,
    restore_path: Path,
) -> str:
    now_str = datetime.now(CST).strftime("%Y-%m-%d %H:%M CST")
    fixes_str = "；".join(asr_fixes[:12]) if asr_fixes else "已做口癖与断句清洗，专有名词首次出现附英文原词"
    raw_name = meta["raw_path"].name
    restore_name = restore_path.name

    lines = [
        f"# 🎤 演讲/对谈逐字稿中文精译版：{meta['title']}",
        "",
        f"- **频道/讲者**：{meta['creator']}（发布平台频道：{meta['channel']}）",
        f"- **首发日期**：`{meta['published_at']}` | **原始链接**：{meta['url']}",
        f"- **三件套互链**：[原文逐字稿]({raw_name}) · [深度还原精炼版（/video-deep-restore）]({restore_name})",
        f"- **原文语言**：`{meta['lang']}` | **总时长**：约 `{meta['duration_min']}` 分钟 | **语义窗口数**：`{len(meta['segments'])}` 段（原文约 `{meta['total_words']:,}` 英文词）",
        f"- **ASR 术语与口癖勘误**：{fixes_str}",
        f"- **精译时间**：`{now_str}`",
        "",
        "---",
        "",
        f"## ⚡ Top {len(meta['top_windows'])} 高密度论断与原话时间窗（中文精译·按时间正序）",
        "",
    ]

    for tw in meta["top_windows"]:
        zh_body = translated_map.get(tw["ts_range"], "").strip()
        lines.append(f"### [{tw['rank']}] `{tw['ts_range']}` (弹药密度分: {tw['score']})")
        for para in zh_body.splitlines():
            p = para.strip()
            if p:
                lines.append(f"> {p}")
        lines.append("")

    lines.extend([
        "---",
        "## 📜 全量分段时间轴逐字稿（中文精译，90s/段，100% 逐段对照）",
        "",
    ])

    for seg in meta["segments"]:
        ts = seg["ts_range"]
        zh_body = re.sub(r"\s*\n+\s*", " ", translated_map[ts]).strip()
        lines.append(f"**[{ts}]** {zh_body}")
        lines.append("")

    return "\n".join(lines)


# ==============================================================================
# Async Workflow Runners (Phase 1 Map + Phase 2 Reduce)
# ==============================================================================

async def translate_and_extract_chunk(task: Dict[str, Any]) -> Dict[str, Any]:
    meta = task["meta"]
    chunk = task["chunk"]
    segs = chunk["segments"]
    expected_ts = [s["ts_range"] for s in segs]

    seg_block_lines = []
    for s in segs:
        wc = len(s["text"].split())
        seg_block_lines.append(f"### [{s['ts_range']}] (en_words={wc})\n{s['text']}\n")
    seg_block = "\n".join(seg_block_lines)

    retry_note = ""
    last_err = ""
    for attempt in range(1, 4):
        prompt = f"""<role>
你是服务于深度知识创作者「阿卷」的**顶级双语同传译员与视频证据提取分析师**。
</role>
<task>
你正在处理视频《{meta['title']}》（讲者/频道：{meta['creator']}）的第 {chunk['index']} 切片（时间窗 `{chunk['start_ts']} - {chunk['end_ts']}`，共 {len(segs)} 个时间窗，约 {chunk['words']} 英文词）。
请严格完成两项任务并通过 `finish` 返回结构化 JSON：
1. **100% 忠实全量中文精译（`translated_windows`）**：
   - **绝对禁止**概括、缩写、跳句或合并时间窗！输入有 `{len(segs)}` 个时间窗（{expected_ts}），输出必须不多不少恰好 `{len(segs)}` 条，且 `ts_range` 严格原样匹配。
   - **忠实口语交锋与逻辑细节**：清理无意义 `[music]`/`[clears throat]`/`um`/`uh` 填充词；将 YouTube 字幕中的 `>>` 换人符转为清晰的换人提示或自然分句（如根据上下文辨识是谁在追问/回答，或标 `[对话切换]`）；修复明显语音识别错听并在 `asr_fixes` 备案（如人名、书名、模型名、经济/对齐术语）。
   - **专业术语保留英文**：关键专有名词（如 recursive self-improvement、humanist superintelligence、mechanism interpretability、OPEX 等）首次出现时用“中文（English）”标注，保留所有具体数字、百分比、人名、书名与比喻细节。
2. **全片防遗忘事实提纯（`chunk_extract`）**：
   - 提取本切片的议题脉络、双人交锋推进、核心论断因果链、全部案例/类比/数据/书名、1-3 句最锋利的中英对照金句、以及值得外部联网查证的高风险断言。
</task>
{retry_note}
<segments_to_translate>
{seg_block}
</segments_to_translate>
<constraint>
直接分析上方原文并用 `finish` 提交完整 JSON，无需调用额外工具。确保所有 {len(segs)} 个 `translated_windows` 字数饱满、与英文原文信息量 1:1 等价。
</constraint>"""

        try:
            res = await agent(
                prompt=prompt,
                schema=CHUNK_MAP_SCHEMA,
                role=f"Translate & Map {meta['video_id']} C{chunk['index']:02d}",
                model=model_translate,
            )
            by_ts = {item["ts_range"].strip(): item["zh_text"].strip() for item in res.get("translated_windows", [])}
            issues = []
            for s in segs:
                ts = s["ts_range"]
                zh = by_ts.get(ts, "")
                wc = len(s["text"].split())
                if not zh:
                    issues.append(f"{ts} 缺失")
                    continue
                if wc >= 60 and _cjk_count(zh) < int(wc * 0.65):
                    issues.append(f"{ts} 译文疑似过度压缩(原文{wc}词, 译文仅{_cjk_count(zh)}汉字)")
                elif wc > 0 and len(zh) < 2:
                    issues.append(f"{ts} 译文为空")
            if not issues:
                return res
            last_err = "; ".join(issues)
            retry_note = f"\n<retry_correction>\n上一次提交未通过完整性校验（{last_err}）。本次必须 100% 逐句完整翻译全部 {len(segs)} 个时间窗，不得压缩概括，严禁遗漏任何一句话！\n</retry_correction>\n"
            log(f"[RETRY {attempt}/3] {meta['video_id']} Chunk {chunk['index']:02d}: {last_err}")
        except Exception as exc:
            last_err = str(exc)
            retry_note = f"\n<retry_correction>\n上一次执行发生异常（{last_err}），请严格按 schema 返回全部 {len(segs)} 个时间窗的完整中文译文与提纯结果。\n</retry_correction>\n"
            log(f"[RETRY {attempt}/3] {meta['video_id']} Chunk {chunk['index']:02d} exception: {last_err}")

    raise RuntimeError(f"{meta['video_id']} Chunk {chunk['index']:02d} failed after 3 attempts: {last_err}")


async def process_single_speech(raw_path: Path) -> Dict[str, Any]:
    meta = parse_speech_file(raw_path)
    vid = meta["video_id"]
    stem = meta["stem"]
    is_native_zh = meta["lang"].lower().startswith("zh")
    zh_path = SPEECH_DIR / f"{stem}_zh.md"
    restore_path = SPEECH_DIR / f"{stem}_restore.md"
    extract_cache_path = CACHE_DIR / f"{stem}_extract.json"

    zh_ok, zh_reason = (True, "native zh skipped") if is_native_zh else check_zh_file_valid(zh_path, meta["segments"])
    restore_ok, restore_reason = check_restore_file_valid(restore_path)
    cache_ok = extract_cache_path.exists() and extract_cache_path.stat().st_size > 200

    if skip_existing and zh_ok and (restore_ok or (phase_mode == "map_only" and cache_ok)):
        log(f"[SKIP] {stem} 已完整存在 ({zh_reason} | {restore_reason if restore_ok else 'extract_cache ready'})")
        return {
            "stem": stem,
            "status": "skipped_existing",
            "zh_path": "" if is_native_zh else str(zh_path),
            "restore_path": str(restore_path),
            "extract_cache_path": str(extract_cache_path) if cache_ok else "",
        }

    phase(f"Phase 1 Map | {stem} ({len(meta['segments'])} segments, ~{meta['total_words']} words)")
    chunks = make_chunks(meta["segments"])
    log(f"{stem}: sliced into {len(chunks)} chunks (max {chunk_max_segments} segs / {chunk_max_words} words per chunk)")

    chunk_results: List[Dict[str, Any]] = []
    for b_idx in range(0, len(chunks), max_translate_concurrency):
        batch = [{"meta": meta, "chunk": c} for c in chunks[b_idx : b_idx + max_translate_concurrency]]
        batch_out = await parallel(batch, translate_and_extract_chunk)
        chunk_results.extend(batch_out)

    translated_map: Dict[str, str] = {}
    all_asr_fixes: List[str] = []
    working_extracts: List[Dict[str, Any]] = []
    seen_fixes = set()

    for res in chunk_results:
        for item in res.get("translated_windows", []):
            translated_map[item["ts_range"].strip()] = item["zh_text"].strip()
        for fx in res.get("asr_fixes", []):
            fxs = fx.strip()
            if fxs and fxs not in seen_fixes:
                seen_fixes.add(fxs)
                all_asr_fixes.append(fxs)
        working_extracts.append(res["chunk_extract"])

    # Deterministic completeness check & write _zh.md
    if not is_native_zh:
        if skip_existing and zh_ok:
            log(f"[KEEP] {zh_path.name} 已完整，跳过覆写 ({zh_reason})")
        else:
            zh_content = build_zh_markdown(meta, translated_map, all_asr_fixes, zh_path, restore_path)
            zh_path.write_text(zh_content, encoding="utf-8")
            ok_after, msg_after = check_zh_file_valid(zh_path, meta["segments"])
            if not ok_after:
                raise RuntimeError(f"Generated {zh_path.name} failed validation: {msg_after}")
            log(f"[OK] Wrote {zh_path.name} ({zh_path.stat().st_size:,}B, {msg_after})")

    # Deterministic persistence of full-video Map working_extracts (anti-context-rot handoff)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    serializable_meta = {
        "stem": stem,
        "file_date": meta["file_date"],
        "video_id": vid,
        "title": meta["title"],
        "creator": meta["creator"],
        "channel": meta["channel"],
        "published_at": meta["published_at"],
        "factcheck_hints": meta["factcheck_hints"],
        "url": meta["url"],
        "lang": meta["lang"],
        "duration_min": meta["duration_min"],
        "window_count": meta["window_count"],
        "total_words": meta["total_words"],
        "raw_path": str(meta["raw_path"]),
        "zh_path": "" if is_native_zh else str(zh_path),
        "restore_path": str(restore_path),
        "top_windows": meta["top_windows"],
    }
    extract_payload = {
        "meta": serializable_meta,
        "asr_fixes": all_asr_fixes,
        "chunk_count": len(chunks),
        "working_extracts": working_extracts,
    }
    extract_cache_path.write_text(json.dumps(extract_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[OK] Saved extract cache: {extract_cache_path.relative_to(PROJECT_ROOT)} ({len(chunks)} chunks)")

    if phase_mode == "map_only":
        return {
            "stem": stem,
            "status": "map_and_zh_completed",
            "zh_path": "" if is_native_zh else str(zh_path),
            "restore_path": str(restore_path),
            "extract_cache_path": str(extract_cache_path),
        }

    if skip_existing and restore_ok:
        log(f"[KEEP] {restore_path.name} 已存在，跳过重生成 ({restore_reason})")
        return {
            "stem": stem,
            "status": "zh_updated_restore_kept",
            "zh_path": "" if is_native_zh else str(zh_path),
            "restore_path": str(restore_path),
            "extract_cache_path": str(extract_cache_path),
        }

    # Phase 2: Reduce via video-deep-restore V3.0 full protocol
    phase(f"Phase 2 Reduce (/video-deep-restore {restore_mode}) | {stem}")
    extract_json = json.dumps(working_extracts, ensure_ascii=False, indent=2)
    today_cst = datetime.now(CST).strftime("%Y-%m-%d")
    zh_link_md = f"[中文精译版]({zh_path.name})" if not is_native_zh else "原片为中文字幕（无需独立译稿）"

    reduce_prompt = f"""<role>
你是 `/video-deep-restore` V3.0 认知提升视频深度完整还原工作台的执行专家。请为本视频生成**零注水、零复读、三标强隔离、经外部事实核验并通过确定性脚本门禁**的深度还原精炼笔记，落盘到：`{restore_path}`。
</role>

<video_metadata>
- 标题: {meta['title']}
- 创作者/嘉宾: {meta['creator']}
- 频道: {meta['channel']}
- 首发日期(published_at): {meta['published_at']}
- 总时长: 约 {meta['duration_min']} 分钟（共 {len(meta['segments'])} 个 90s 时间窗，约 {meta['total_words']:,} 英文词）
- 原始链接: {meta['url']}
- 原文逐字稿路径: {meta['raw_path']}
- 中文精译逐字稿路径: {zh_path if not is_native_zh else 'N/A'}
- 输出目标路径: {restore_path}
- ASR 术语勘误记录: {'; '.join(all_asr_fixes[:12]) if all_asr_fixes else '已完成口癖清理与专有名词校准'}
- 优先联网核验建议（以实际检索核实为准）: {meta['factcheck_hints'] or '请结合下方底稿 claims_to_factcheck 自主筛选 2–4 条高风险断言'}
</video_metadata>

<working_extract_all_chunks>
以下是全片从 00:00 到片尾每一个切片的完整结构化事实底稿（已覆盖全部 {len(chunks)} 个切片，杜绝虎头蛇尾）：
{extract_json}
</working_extract_all_chunks>

<mandatory_execution_steps>
1. **核对精确原话上下文（按需 `read_file`）**：
   对于核心命题和关键金句，如底稿细节不足，请使用 `read_file` 定向精查 `{zh_path if not is_native_zh else meta['raw_path']}` 或 `{meta['raw_path']}` 对应段，确保案例数据、对话交锋归属（如访谈/辩论双方各自观点）与 `[MM:SS]` 时间码 100% 精准无误。
2. **Stage 3 主动联网事实核验（强制执行）**：
   使用 `search_web` 对全片 **2–4 条最高风险断言**（`study` 模式 **≥5 条**）执行一手外部核查（例如：原片引用的书籍/论文真实出版信息与核心结论、统计数据口径如全球日均死亡人数/企业营收估值/实验室内部研发占比、受访者背景等）。每条在文中使用标准无空格状态徽章：`✅已核实` / `⚠️口径偏差` / `❌原片有误` / `❓未查到` / `📌仅原片陈述`。
3. **严格按 V3.0 正交 8 大模块与红线规范撰写 `{restore_path}`**：
   使用 `write_file(Overwrite=True)` 写入完整笔记。必须严格满足以下格式与 `verify_restore_note.py --mode {restore_mode}` 全部 12 项门禁要求：
   - **YAML Frontmatter**：置顶包含 `title`、`creator`、`platform: "YouTube"`、`published_at: "{meta['published_at']}"`、`duration: "约 {meta['duration_min']} 分钟"`、`genre`、`restore_mode: "{restore_mode}"`、`fidelity_level: "full_transcript"`、`source_url: "{meta['url']}"`、`tags`、`created_at: "{today_cst}"`。
   - **8 个标准二级标题（完整 8 模块，模式为 `full`/`study` 时缺一不可）**：
     1. `## 一、📋 视频档案与逻辑骨架总览`（包含档案表 + 三件套互链 `[原文逐字稿]({raw_path.name}) · {zh_link_md}` + 一句话可反驳核心命题 + `flowchart TD` Mermaid 全片逻辑骨架图，节点 6–12 个，**所有含括号/冒号/空格的节点文本必须用双引号包裹**如 `A["开场悖论：..."]`，禁用 `mindmap`）
     2. `## 二、🗺️ 叙事脉络与时间轴还原`（按全片自然结构分 4–7 节涵盖从 `00:00` 到片尾的完整进程，每节交代起止时间码、推进手法与承上启下；访谈/辩论显式标出双方交锋角色；不在这里复制第三章长篇论证）
     3. `## 三、🎯 核心命题·深度完整还原`（按真实密度提炼 4–8 个 `### 🔷 核心命题 0X：...`，颠覆常识直接加 ` 🔴 反常识` 徽章；每条严格分 **【A. 视频原意层（忠实还原）】** 含 `① 完整表述 [原片] [MM:SS]`、`② 完整推理链 [原片]`（出发点→推导步骤→结论）、`③ 支撑案例/数据/故事（完整还原）`；与 **【B. 认知增量层（深度挖掘）】** 含 `④ 隐含假设与前置条件 [AI推演]`、`⑤ 认知分水岭`、`⑥ 现实落点`）
     4. `## 四、🧩 思维模型与可复用框架`（若原片确实提出了可迁移方法论/条件清单/决策模型如四条件检验或Pacing Framework，则结构化拆解；若纯思辨无独立系统模型，则诚实声明略过，严禁硬造伪模型）
     5. `## 五、💎 高密证据库与语境金句`（5.1 完整语境金句库带中英双语原话+`[MM:SS]`+语境+穿透力解析；5.2 被轻描淡写的高价值信号；5.3 数据、研究、书籍与事件核验账本表含 `[外部核实]` 与状态图标）
     6. `## 六、🔄 认知跃迁速查矩阵`（3–6 行高压缩复盘表：认知维度 | 旧心智模型 | 新心智模型 | 跃迁触发机制，每格 ≤2 句，**勿直接复制第三章 ≥32 字原句**）
     7. `## 七、⚠️ 批判性审视、立场拆解与事实核查`（7.1 创作者生态位与利益立场偏向；7.2 论证漏洞；7.3 适用边界；7.4 **钢人反方（Steelman Counter-Argument）**针对具体命题编号；7.5 **外部事实核查与勘误汇总 `[外部核实]`** 表格）
     8. `## 八、✅ 分层行动转化、知识外延与锚定评估`（8.1 若偏实操则行动清单，若纯思辨/宏观辩论则给 `3–5 个高质量现实自检问题 + 观察指标` 严禁硬凑打卡；8.2 知识延伸网络每条书单/概念严格标 `[原片提及]` 或 `[AI延伸推荐]` 零编造；8.3 锚定式 5 维客观评估表含具体 `` `X.X / 5` `` 分数+扣分硬理由，**严禁 5 项全打 5.0/5** + 一句话总评 + 看片直跳 `[MM:SS]` 建议）
   - **硬性排雷铁律（触发即判 FAIL）**：
     - 全文（非 `>` 引用块内）**严禁出现**「诸如此类」「以此类推」「此处省略」「略过不表」「结构完全同上」「同上格式」「举了一个…例子。」。
     - 全文（非 `>` 引用块内）**严禁任何句子以 `等。`、`等等。`、`等！` 或行末孤立 `等` 结尾**（`verify_restore_note.py` 正则 `(?:等等|等)[。！\n]` 会直接报错！请改用「包括 A 与 B」「涵盖 X、Y 等领域」或直接列举具体项收尾）。
     - 保持全文 `[原片]`、`[AI推演]`、`[外部核实]` 大量显式标注（各 ≥6 处）与 ≥12 处 `[MM:SS]` 回跳锚点。
     - 避免在不同 `##` 一级分章之间复制粘贴 ≥32 字符的相同长句。
4. **Stage 5 确定性门禁自检与清零**：
   写出 `{restore_path}` 后，必须使用 `run_command` 运行：
   ```bash
   python3 {VERIFY_SCRIPT} "{restore_path}" --mode {restore_mode}
   ```
   检查输出中的每一个 `[FAIL]` 与 `[WARN]`：若有任一 `[FAIL]` 或可消除的 `[WARN]`，立刻用 `edit_file` 修改 `{restore_path}` 并重新运行门禁脚本，直到 **FAIL=0 且 WARN=0**（脚本退出码为 0）后再调用 `finish` 返回结果。
</mandatory_execution_steps>"""

    res = await agent(
        prompt=reduce_prompt,
        schema=RESTORE_RESULT_SCHEMA,
        role=f"Video Deep Restore {vid}",
        type_name="self",
        model=model_restore,
    )
    res["stem"] = stem
    res["zh_path"] = "" if is_native_zh else str(zh_path)
    return res


# ==============================================================================
# Entrypoint Execution
# ==============================================================================

targets = discover_target_files(input_files)
if not targets:
    log("未发现需要处理的原始逐字稿文件。")
    final_summary = {"processed": 0, "results": []}
else:
    log(f"发现 {len(targets)} 份演讲逐字稿待处理: {[t.name for t in targets]}")
    outcomes = await pipeline(targets, process_single_speech)
    final_summary = {"processed": len(outcomes), "results": outcomes}

print(json.dumps(final_summary, ensure_ascii=False, indent=2))
