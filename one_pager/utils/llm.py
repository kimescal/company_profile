# utils/llm.py

import logging
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
from config import LLM_API_URL, LLM_API_KEY, LLM_MODEL_NAME


logger = logging.getLogger(__name__)


class LLMService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.llm = ChatOpenAI(
            openai_api_base=LLM_API_URL,
            openai_api_key=LLM_API_KEY,
            model_name=LLM_MODEL_NAME,
            temperature=0.3
        )

    async def generate_text(self, prompt: str) -> str:
        try:
            message = HumanMessage(content=prompt)
            response = await self.llm.ainvoke([message])
            return (response.content or "").strip()
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return ""


llm_service = LLMService()