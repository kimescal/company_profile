import requests
import json

# 研报检索接口示例 - 检索chunks
def search_chunks():
    url = "http://iirp.citicsinfo.com/research/api/report/chat_chunks"

    headers = {
        'Authorization': 'Bearer Y6bTEE6GdJwJkCFOwZqbqXeCskOq_SnJmn6z5dTOsCojWEWIxrpDXOpvqp_fePDK81bd9embFS9cMAOjsqxd10q',  # 替换为你的token
        'Content-Type': 'application/json'
    }

    # 请求体 - 检索智能体相关内容
    payload = {
        "date_filter": "auto",
        "start_date": None,
        "end_date": None,
        "history": [],
        "question": "寒武纪",
        "advanced_search": [
            {
                "index_name": "newyanbao_main",
                "collection_name": "newyanbao_main",
                "doc_id": "",
                "is_remote": True
            }
        ],
        "use_search_engine": False,
        "check_should_search": True,
        "publish": "",
        "doc_type": "",
        "answer_lang": ""
    }

    # 发送请求
    response = requests.post(url, headers=headers, json=payload)

    # 检查响应状态
    if response.status_code == 200:
        result = response.json()

        chunks = result.get('chunks', [])
        print(f"找到 {len(chunks)} 个相关内容片段\n")

        # 打印前3个结果
        for i, chunk in enumerate(chunks):
            print(f"--- 结果 {i+1} ---")
            print(f"标题: {chunk.get('标题')}")
            print(f"发布机构: {chunk.get('发布机构') or '无'}")
            print(f"日期: {chunk.get('日期')}")
            print(f"类型: {', '.join(chunk.get('类型', []))}")
            print(f"内容预览: {chunk.get('内容', '')[:100]}...")
            print(f"分数: {chunk.get('分数')}")
            print()
    else:
        print(f"请求失败: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    search_chunks()