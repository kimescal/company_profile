# 估值

from utils.llm import call_llm

def generate_valuation(chunks):
    prompt = f"总结公司估值与预期：{chunks}"
    return call_llm(prompt)