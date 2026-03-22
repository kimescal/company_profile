# 不用llm

def generate_financial(data):
    return {
        "收入": data["revenue"],
        "利润": data["profit"],
        "增长率": data["growth"]
    }