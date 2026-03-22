# 产销链

from utils.llm import call_llm

def generate_supply_chain(chunks):
    prompt = f"总结公司客户和供应链：{chunks}"
    return call_llm(prompt)