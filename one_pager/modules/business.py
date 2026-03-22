# 业务拆分

from utils.llm import call_llm

def generate_business(chunks):
    prompt = f"总结公司业务结构：{chunks}"
    return call_llm(prompt)