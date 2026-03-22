# services/news_service.py

import requests
from typing import List, Dict, Any


NEWS_URL = "http://ai-api.citicsinfo.com/search/v1/baidu"

# 接口支持的固定时间表达
NEWS_TIME_RANGE_MAP = {
    "today": "now/d",
    "1w": "now-1w/d",
    "2w": "now-2w/d",
    "1M": "now-1M/d",
    "3M": "now-3M/d",
    "6M": "now-6M/d",
    "1y": "now-1y/d",
}


def _safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def get_news(
    query: str,
    range_key: str = "1M",
    size: int = 20,
    timeout: int = 20,
) -> List[Dict[str, Any]]:
    """
    调新闻接口，返回 references 列表

    range_key 可选：
    today / 1w / 2w / 1M / 3M / 6M / 1y
    """
    gte_value = NEWS_TIME_RANGE_MAP.get(range_key, "now-1M/d")

    data = {
        "query": query,
        "search_filter": {
            "range": {
                "page_time": {
                    "gte": gte_value,
                    "lte": "now/d"
                }
            }
        },
    }

    try:
        res = requests.post(NEWS_URL, json=data, timeout=timeout)
        res.raise_for_status()
        result = res.json()
    except Exception as e:
        print(f"[news_service] 请求失败: {e}")
        return []

    references = result.get("references", [])
    if not isinstance(references, list):
        return []

    return references[:size]


def _normalize_news_item(item: Dict[str, Any], idx: int) -> Dict[str, Any]:
    news_id = item.get("id") or f"news_{idx}"
    title = _safe_str(item.get("title"))
    date = _safe_str(item.get("date"))
    content = _safe_str(item.get("content"))
    snippet = _safe_str(item.get("snippet"))
    website = _safe_str(item.get("website"))
    url = _safe_str(item.get("url"))

    authority_score = item.get("authority_score", 0)
    rerank_score = item.get("rerank_score", 0)

    final_content = content or snippet
    merged_content = f"{title}\n{final_content}".strip()

    score = 0.0
    try:
        score += float(authority_score or 0)
    except Exception:
        pass
    try:
        score += float(rerank_score or 0)
    except Exception:
        pass

    return {
        "id": str(news_id),
        "title": title,
        "content": merged_content,
        "date": date,
        "source_org": website,
        "category": ["新闻"],
        "score": score,
        "url": url,
        "source": "news",
        "raw": item,
    }


def normalize_news_to_chunks(news_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    chunks = []
    for idx, item in enumerate(news_list):
        if not isinstance(item, dict):
            continue

        normalized = _normalize_news_item(item, idx)
        if not normalized["content"]:
            continue

        chunks.append(normalized)

    return chunks


def _contains_any(text: str, keywords: List[str]) -> bool:
    return any(kw in text for kw in keywords)


def filter_news_for_profile(news_chunks: List[Dict[str, Any]], top_k: int = 6) -> List[Dict[str, Any]]:
    low_value_keywords = [
        "融资买入", "融资净买入", "融资余额", "融券卖出",
        "龙虎榜", "主力资金", "资金流向",
        "涨停", "跌停", "收盘上涨", "收盘下跌", "盘口异动",
    ]

    positive_keywords = [
        "年报", "季报", "业绩预告", "业绩快报",
        "发布", "推出", "进展", "合作", "中标", "订单",
        "测试", "验证", "量产", "导入", "开源",
        "芯片", "产品", "客户", "AI", "算力",
    ]

    result = []
    for chunk in news_chunks:
        text = f"{chunk.get('title', '')}\n{chunk.get('content', '')}"

        if _contains_any(text, low_value_keywords):
            continue

        if _contains_any(text, positive_keywords):
            result.append(chunk)

    if len(result) < 3:
        for chunk in news_chunks:
            text = f"{chunk.get('title', '')}\n{chunk.get('content', '')}"
            if _contains_any(text, low_value_keywords):
                continue
            if chunk not in result:
                result.append(chunk)
            if len(result) >= top_k:
                break

    return result[:top_k]


def filter_news_for_events(news_chunks: List[Dict[str, Any]], top_k: int = 8) -> List[Dict[str, Any]]:
    low_value_keywords = [
        "融资买入", "融资净买入", "融资余额", "融券卖出",
        "龙虎榜", "主力资金", "资金流向",
        "涨停", "跌停", "收盘上涨", "收盘下跌", "盘口异动",
        "股价异动", "成交额", "换手率",
    ]

    catalyst_keywords = [
        "年报", "半年报", "季报", "业绩预告", "业绩快报",
        "发布", "披露", "公告",
        "量产", "测试", "验证", "导入",
        "订单", "中标", "合作", "签约",
        "开源", "上线", "推出",
        "政策", "补贴", "招标",
        "芯片", "新产品", "客户",
    ]

    result = []
    for chunk in news_chunks:
        text = f"{chunk.get('title', '')}\n{chunk.get('content', '')}"

        if _contains_any(text, low_value_keywords):
            continue

        if _contains_any(text, catalyst_keywords):
            result.append(chunk)

    return result[:top_k]