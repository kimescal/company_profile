from typing import List, Dict, Any
from config import (
    GLOBAL_RERANK_RATIO,
    GLOBAL_RERANK_MIN_K,
    GLOBAL_RERANK_MAX_K,
    MODULE_TOP_K,
)


def _safe_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _token_hit_score(query: str, text: str) -> float:
    if not text:
        return 0.0

    score = 0.0

    if query and query in text:
        score += 10.0

    for ch in query:
        if ch and ch in text:
            score += 1.0

    text_len = len(text)
    if text_len < 30:
        score -= 1.0
    elif 80 <= text_len <= 500:
        score += 1.5
    elif text_len > 500:
        score += 1.0

    return score


def _keyword_boost(text: str, keywords: List[str]) -> float:
    if not text or not keywords:
        return 0.0

    score = 0.0
    for kw in keywords:
        if kw and kw in text:
            score += 2.0
    return score


def score_chunk(
    query: str,
    chunk: Dict[str, Any],
    extra_keywords: List[str] | None = None,
) -> float:
    title = _safe_text(chunk.get("title"))
    content = _safe_text(chunk.get("content"))
    category = " ".join(chunk.get("category", []) or [])
    source_org = _safe_text(chunk.get("source_org"))

    score = 0.0
    score += _token_hit_score(query, content)
    score += _token_hit_score(query, title) * 1.5
    score += _token_hit_score(query, category) * 0.8
    score += _token_hit_score(query, source_org) * 0.5

    if extra_keywords:
        score += _keyword_boost(title, extra_keywords) * 1.5
        score += _keyword_boost(content, extra_keywords)

    raw_score = chunk.get("score", 0)
    try:
        raw_score = float(raw_score)
        score += min(raw_score / 100000.0, 3.0)
    except Exception:
        pass

    return round(score, 4)


def deduplicate_chunks(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen_ids = set()
    seen_texts = set()
    result = []

    for chunk in chunks:
        chunk_id = _safe_text(chunk.get("id"))
        content = _safe_text(chunk.get("content"))
        text_key = content[:200]

        if chunk_id and chunk_id in seen_ids:
            continue
        if text_key and text_key in seen_texts:
            continue

        if chunk_id:
            seen_ids.add(chunk_id)
        if text_key:
            seen_texts.add(text_key)

        result.append(chunk)

    return result


def _calc_dynamic_global_top_k(total_count: int) -> int:
    """
    动态计算全局保留数
    例如：
    - 20条 -> 保留15
    - 30条 -> 保留22
    - 40条 -> 保留30
    """
    if total_count <= 0:
        return 0

    k = int(total_count * GLOBAL_RERANK_RATIO)

    if k < GLOBAL_RERANK_MIN_K:
        k = min(total_count, GLOBAL_RERANK_MIN_K)

    if k > GLOBAL_RERANK_MAX_K:
        k = GLOBAL_RERANK_MAX_K

    return min(k, total_count)


def global_rerank_chunks(
    query: str,
    chunks: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    cleaned = []
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        content = _safe_text(chunk.get("content"))
        if not content:
            continue
        cleaned.append(chunk)

    cleaned = deduplicate_chunks(cleaned)

    scored = []
    for chunk in cleaned:
        chunk_copy = dict(chunk)
        chunk_copy["global_rerank_score"] = score_chunk(query, chunk_copy)
        scored.append(chunk_copy)

    scored.sort(key=lambda x: x["global_rerank_score"], reverse=True)

    top_k = _calc_dynamic_global_top_k(len(scored))
    return scored[:top_k]


def module_rerank_chunks(
    query: str,
    chunks: List[Dict[str, Any]],
    module_keywords: List[str],
    top_k: int = MODULE_TOP_K,
) -> List[Dict[str, Any]]:
    scored = []
    for chunk in chunks:
        chunk_copy = dict(chunk)
        chunk_copy["module_rerank_score"] = score_chunk(
            query=query,
            chunk=chunk_copy,
            extra_keywords=module_keywords,
        )
        scored.append(chunk_copy)

    scored.sort(key=lambda x: x["module_rerank_score"], reverse=True)
    return scored[: min(top_k, len(scored))]