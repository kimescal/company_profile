import requests
from typing import List, Dict, Any, Optional

    url = "http://iirp.citicsinfo.com/research/api/report/chat_chunks"
RAG_URL = "http://iirp.citicsinfo.com/research/api/report/chat_chunks"
RAG_TOKEN = "Bearer Y6bTEEGdJwJkCFQWZgbqXeCsk0q_SnJmn6z5dTOsCojWEWIxrpDXQpvqp_fePDK81bd9embFS9cMAOjsgxd10g"


ADVANCED_SEARCH_CONFIG = [
    {
        "index_name": "newyanbao_main",
        "collection_name": "newyanbao_main",
        "doc_id": "",
        "is_remote": True
    },
    {
        "index_name": "yanbao_zhongxin1",
        "collection_name": "yanbao_zhongxin1",
        "doc_id": "",
        "is_remote": False
    },
    {
        "index_name": "yanbao_zhongxin2",
        "collection_name": "yanbao_zhongxin2",
        "doc_id": "",
        "is_remote": False
    },
    {
        "index_name": "yanbao_zhongxin3",
        "collection_name": "yanbao_zhongxin3",
        "doc_id": "",
        "is_remote": False
    },
    {
        "index_name": "yanbao_zhongxin4",
        "collection_name": "yanbao_zhongxin4",
        "doc_id": "",
        "is_remote": False
    },
    {
        "index_name": "notice_main",
        "collection_name": "notice_main",
        "doc_id": "",
        "is_remote": True
    },
    {
        "index_name": "new_person_knowledge",
        "collection_name": "new_person_knowledge",
        "doc_id": "",
        "is_remote": False
    },
    {
        "index_name": "newyanbao_eng_main",
        "collection_name": "newyanbao_eng_main",
        "doc_id": "",
        "is_remote": True
    }
]


def _normalize_chunk(chunk: Dict[str, Any], idx: int) -> Dict[str, Any]:
    """
    将接口原始chunk统一转换成项目内部使用格式
    """
    chunk_id = chunk.get("ID") or chunk.get("id") or f"chunk_{idx}"
    title = chunk.get("标题", "") or chunk.get("title", "")
    content = chunk.get("内容", "") or chunk.get("content", "")
    date = chunk.get("日期", "") or chunk.get("date", "")
    source_org = chunk.get("发布机构", "") or chunk.get("source_org", "")
    category = chunk.get("类型", []) or chunk.get("category", [])
    score = chunk.get("分数", 0) or chunk.get("score", 0)
    sid = chunk.get("sid", "")
    index_name = chunk.get("index_name", "")
    url = chunk.get("url", "")

    if isinstance(category, str):
        category = [category]
    if not isinstance(category, list):
        category = []

    return {
        "id": str(chunk_id),
        "sid": sid,
        "index_name": index_name,
        "title": str(title).strip(),
        "content": str(content).strip(),
        "date": str(date).strip(),
        "source_org": str(source_org).strip(),
        "category": category,
        "score": score,
        "url": str(url).strip(),
        "source": "rag",
        "raw": chunk,   # 原始数据保留，方便后续排查
    }


def get_rag_chunks(
    query: str,
    limit: Optional[int] = 30,
    history: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """
    调用RAG接口，返回标准化后的chunks

    返回字段示例：
    [
        {
            "id": "...",
            "sid": "...",
            "index_name": "...",
            "title": "...",
            "content": "...",
            "date": "...",
            "source_org": "...",
            "category": [...],
            "score": 123.45,
            "url": "...",
            "source": "rag",
            "raw": {...}
        }
    ]
    """
    headers = {
        "Authorization": RAG_TOKEN,
        "Content-Type": "application/json"
    }

    payload = {
        "date_filter": "auto",
        "start_date": None,
        "end_date": None,
        "history": history or [],
        "question": query,
        "advanced_search": ADVANCED_SEARCH_CONFIG,
        "use_search_engine": False,
        "check_should_search": True,
        "publish": "",
        "doc_type": "",
        "answer_lang": ""
    }

    try:
        response = requests.post(
            RAG_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"[RAG请求失败] {e}")
        return []

    try:
        result = response.json()
    except ValueError:
        print("[RAG响应解析失败] 返回内容不是合法JSON")
        print(response.text[:1000])
        return []

    chunks = result.get("chunks", [])
    if not isinstance(chunks, list):
        print("[RAG响应异常] chunks 不是列表")
        return []

    normalized_chunks = []
    for idx, chunk in enumerate(chunks):
        if not isinstance(chunk, dict):
            continue

        normalized = _normalize_chunk(chunk, idx)

        # 过滤掉空内容
        if not normalized["content"]:
            continue

        normalized_chunks.append(normalized)

    if limit is not None:
        normalized_chunks = normalized_chunks[:limit]

    return normalized_chunks


if __name__ == "__main__":
    query = "寒武纪"
    chunks = get_rag_chunks(query, limit=30)

    print(f"找到 {len(chunks)} 个标准化 chunk\n")

    for i, chunk in enumerate(chunks[:5], 1):
        print(f"---- 结果 {i} ----")
        print(f"id: {chunk['id']}")
        print(f"title: {chunk['title']}")
        print(f"source_org: {chunk['source_org'] or '无'}")
        print(f"date: {chunk['date']}")
        print(f"category: {', '.join(chunk['category']) if chunk['category'] else '无'}")
        print(f"score: {chunk['score']}")
        print(f"content: {chunk['content'][:120]}...")
        print()