from utils.llm import call_llm, build_reference_text


def generate_risk(chunks):
    ref_text, ref_map = build_reference_text(chunks)

    prompt = f"""
总结公司主要风险：

要求：
1. 分类列出（客户/技术/政策/财务）
2. 每条风险附引用 [x]

资料：
{ref_text}
"""

    content = call_llm(prompt)

    return {
        "content": content,
        "references": ref_map
    }