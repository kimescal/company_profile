one_pager/
│
├── main.py                  # 总入口（聚合）
│
├── services/
│   ├── news_service.py      # 新闻接口
│   ├── market_service.py    # 数据库行情
│   ├── rag_service.py       # RAG接口
│
├── processors/
│   ├── chunk_classifier.py  # chunk分类
│
├── modules/
│   ├── profile.py           # 公司近况
│   ├── logic.py             # 核心逻辑
│   ├── business.py          # 业务拆分
│   ├── supply_chain.py      # 产销链
│   ├── financial.py         # 财务
│   ├── events.py            # 催化事件
│   ├── risk.py              # 风险
│   ├── valuation.py         # 估值
│
└── utils/
    ├── llm.py               # LLM调用







-----------------------------------------------------------2-----------------------------------------------------



one_pager/
│
├── main.py
├── config.py
│
├── services/
│   ├── news_service.py
│   ├── market_service.py
│   ├── rag_service.py
│
├── processors/
│   ├── chunk_classifier.py
│   ├── reranker.py
│
├── modules/
│   ├── profile.py
│   ├── logic.py
│   ├── business.py
│   ├── supply_chain.py
│   ├── financial.py
│   ├── events.py
│   ├── risk.py
│   ├── valuation.py
│
└── utils/
    ├── llm.py