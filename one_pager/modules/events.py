# modules/events.py

from typing import List, Dict, Any
from config import EVENTS_RAG_TOP_K, EVENTS_NEWS_TOP_K
from utils.llm import llm_service


def _sort_by_date_desc(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(chunks, key=lambda x: x.get("date", ""), reverse=True)


def _build_reference_text(chunks: List[Dict[str, Any]]):
    ref_map = {}
    lines = []

    for i, chunk in enumerate(chunks, 1):
        ref_map[i] = chunk
        source = chunk.get("source", "")
        title = chunk.get("title", "")
        date = chunk.get("date", "")
        content = chunk.get("content", "")
        lines.append(f"[{i}] 来源={source} 日期={date} 标题={title}\n{content}")

    return "\n\n".join(lines), ref_map


async def generate_events(
    rag_chunks: List[Dict[str, Any]],
    news_chunks: List[Dict[str, Any]],
) -> Dict[str, Any]:
    rag_top = _sort_by_date_desc(rag_chunks)[:EVENTS_RAG_TOP_K]
    news_top = _sort_by_date_desc(news_chunks)[:EVENTS_NEWS_TOP_K]

    merged_chunks = rag_top + news_top
    merged_chunks = _sort_by_date_desc(merged_chunks)

    ref_text, ref_map = _build_reference_text(merged_chunks)

    prompt = f"""
你是资深投研分析师，请根据以下资料整理“催化事件时间表”。

输出要求：
1. 按时间顺序梳理重要事件
2. 每条事件包含：时间 / 事件 / 影响
3. 重点提炼：业绩披露、产品发布、客户测试、量产、合作、中标、政策变化等
4. 不要写无关的股价波动、融资融券、资金流向
5. 如果某条资料是未来预期事件，可以写成“预计/预期”
6. 每条后面标注引用编号，例如 [2][5]

资料如下：
{ref_text}
"""

    content = await llm_service.generate_text(prompt)

    return {
        "content": content,
        "references": ref_map
    }