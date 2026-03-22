# main.py

import asyncio

from services.rag_service import get_rag_chunks
from services.news_service import (
    get_news,
    normalize_news_to_chunks,
    filter_news_for_profile,
    filter_news_for_events,
)
from modules.profile import generate_profile
from modules.events import generate_events


async def main():
    query = "寒武纪"

    rag_chunks = get_rag_chunks(query, limit=30)
    print(f"[INFO] rag_chunks: {len(rag_chunks)}")

    profile_news_raw = get_news(query=query, range_key="1M", size=20)
    profile_news_chunks = normalize_news_to_chunks(profile_news_raw)
    profile_news_chunks = filter_news_for_profile(profile_news_chunks, top_k=6)
    print(f"[INFO] profile_news_chunks: {len(profile_news_chunks)}")

    events_news_raw = get_news(query=query, range_key="3M", size=30)
    events_news_chunks = normalize_news_to_chunks(events_news_raw)
    events_news_chunks = filter_news_for_events(events_news_chunks, top_k=8)
    print(f"[INFO] events_news_chunks: {len(events_news_chunks)}")

    profile_result, events_result = await asyncio.gather(
        generate_profile(
            rag_chunks=rag_chunks,
            news_chunks=profile_news_chunks,
        ),
        generate_events(
            rag_chunks=rag_chunks,
            news_chunks=events_news_chunks,
        )
    )

    print("===== 公司近况 =====")
    print(profile_result["content"])
    print()

    print("===== 催化事件 =====")
    print(events_result["content"])
    print()


if __name__ == "__main__":
    asyncio.run(main())