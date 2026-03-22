from utils.llm import call_llm, build_reference_text


def generate_logic(chunks):
    ref_text, ref_map = build_reference_text(chunks)

    prompt = f"""
你是资深卖方分析师，请基于以下资料总结公司核心投资逻辑：

要求：
1. 条理清晰，分点表达
2. 每个观点后标注引用编号，如 [1][3]
3. 语言专业、简洁

资料：
{ref_text}
"""

    content = call_llm(prompt)

    return {
        "content": content,
        "references": ref_map
    }