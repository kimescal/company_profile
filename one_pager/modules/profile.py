# modules/profile.py

from typing import List, Dict, Any
from config import PROFILE_RAG_TOP_K, PROFILE_NEWS_TOP_K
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


async def generate_profile(
    rag_chunks: List[Dict[str, Any]],
    news_chunks: List[Dict[str, Any]],
) -> Dict[str, Any]:
    rag_top = _sort_by_date_desc(rag_chunks)[:PROFILE_RAG_TOP_K]
    news_top = _sort_by_date_desc(news_chunks)[:PROFILE_NEWS_TOP_K]

    merged_chunks = rag_top + news_top
    ref_text, ref_map = _build_reference_text(merged_chunks)

    prompt = f"""
你是资深卖方分析师，请根据以下资料生成“公司近况跟踪”模块。

写作要求：
1. 只总结最近阶段最重要的经营、产品、客户、业绩、行业变化
2. 输出1段总述 + 3-5个要点
3. 语言简洁、专业，偏投研风格
4. 不要编造，没有信息就不要写
5. 每个关键结论后面标注引用编号，例如 [1][3]

资料如下：
{ref_text}
"""

    content = await llm_service.generate_text(prompt)

    return {
        "content": content,
        "references": ref_map
    }