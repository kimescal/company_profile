from typing import List, Dict, Any
from config import MODULE_TOP_K, MODULE_MIN_K
from processors.reranker import module_rerank_chunks


MODULE_RULES = {
    "公司近况": [
        "近况", "最新", "进展", "发布", "公告", "年报", "季报", "快报", "预告",
        "订单", "客户", "测试", "量产", "签约", "落地"
    ],
    "核心投资逻辑": [
        "核心逻辑", "投资逻辑", "成长", "壁垒", "竞争力", "龙头", "驱动",
        "国产替代", "算力", "AI", "推理", "训练", "商业化"
    ],
    "催化事件": [
        "催化", "时间表", "预期", "发布", "量产", "测试", "验证", "订单",
        "招标", "中标", "上线", "开源", "合作", "业绩预告"
    ],
    "公司业务拆分": [
        "业务", "收入", "分部", "产品线", "云端", "边缘", "软件", "授权",
        "结构", "占比", "毛利率"
    ],
    "产销链分析": [
        "客户", "供应商", "采购", "销售", "出货", "订单", "代工", "封测",
        "字节", "阿里", "京东", "快手", "美团"
    ],
    "公司财务数据分析": [
        "营收", "收入", "利润", "净利润", "扣非", "毛利率", "费用率", "现金流",
        "资产", "负债", "研发", "存货", "周转"
    ],
    "公司调研大纲": [
        "调研", "关注点", "问题", "验证", "跟踪", "核心问题", "关键问题",
        "产能", "测试进展", "客户导入"
    ],
    "行业分析及同业对比": [
        "行业", "竞争", "对比", "可比公司", "英伟达", "海光", "摩尔线程",
        "市场规模", "份额", "竞争格局", "国产AI芯片"
    ],
    "盈利预测与估值": [
        "预测", "估值", "PE", "PS", "EPS", "市值", "目标价",
        "2026E", "2027E", "一致预期"
    ],
    "风险提示": [
        "风险", "不及预期", "波动", "竞争加剧", "客户集中", "供应链",
        "出口限制", "技术迭代", "存货跌价", "政策"
    ],
}


def _safe_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _merge_chunk_text(chunk: Dict[str, Any]) -> str:
    title = _safe_text(chunk.get("title"))
    content = _safe_text(chunk.get("content"))
    category = " ".join(chunk.get("category", []) or [])
    source_org = _safe_text(chunk.get("source_org"))
    return f"{title}\n{content}\n{category}\n{source_org}"


def _rule_score(text: str, keywords: List[str]) -> float:
    score = 0.0
    for kw in keywords:
        if kw and kw in text:
            score += 1.0
    return score


def _fill_from_global_pool(
    module_candidates: List[Dict[str, Any]],
    global_chunks: List[Dict[str, Any]],
    need_count: int,
) -> List[Dict[str, Any]]:
    if len(module_candidates) >= need_count:
        return module_candidates

    existing_ids = {str(c.get("id")) for c in module_candidates}
    filled = list(module_candidates)

    for chunk in global_chunks:
        chunk_id = str(chunk.get("id"))
        if chunk_id in existing_ids:
            continue
        filled.append(chunk)
        existing_ids.add(chunk_id)
        if len(filled) >= need_count:
            break

    return filled


def classify_chunks_to_modules(
    query: str,
    chunks: List[Dict[str, Any]],
    module_top_k: int = MODULE_TOP_K,
) -> Dict[str, List[Dict[str, Any]]]:
    module_candidates: Dict[str, List[Dict[str, Any]]] = {
        module_name: [] for module_name in MODULE_RULES
    }

    for chunk in chunks:
        text = _merge_chunk_text(chunk)

        for module_name, keywords in MODULE_RULES.items():
            score = _rule_score(text, keywords)
            if score > 0:
                chunk_copy = dict(chunk)
                chunk_copy["module_rule_score"] = score
                module_candidates[module_name].append(chunk_copy)

    final_result: Dict[str, List[Dict[str, Any]]] = {}

    for module_name, candidates in module_candidates.items():
        candidates = _fill_from_global_pool(
            module_candidates=candidates,
            global_chunks=chunks,
            need_count=MODULE_MIN_K,
        )

        final_result[module_name] = module_rerank_chunks(
            query=query,
            chunks=candidates,
            module_keywords=MODULE_RULES[module_name],
            top_k=min(module_top_k, len(candidates)),
        )

    return final_result