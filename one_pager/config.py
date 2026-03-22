
# config.py

RAG_URL = "http://iirp.citicsinfo.com/research/api/report/chat_chunks"
RAG_TOKEN = "Bearer Y6bTEEgdJwJkCFQWZqbqXeCsk0q_SnJmn6z5dTOsCojWEWIxrpDXOpvqp_fePDK81bd9embFS9cMAOjsqxd10g"

NEWS_URL = "http://ai-api.citicsinfo.com/search/v1/baidu"

LLM_API_URL = "http://ai-api.citicsinfo.com/v1"
LLM_API_KEY = "b4f7cada-6a71-4a26-b543-fe8c81498ba6"
LLM_MODEL_NAME = "qwen3.5-397b-local"

REQUEST_TIMEOUT = 30

PROFILE_RAG_TOP_K = 4
PROFILE_NEWS_TOP_K = 6

EVENTS_RAG_TOP_K = 4
EVENTS_NEWS_TOP_K = 8