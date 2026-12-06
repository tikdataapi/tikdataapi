"""CrewAI tools over the tikdataapi REST API. pip install crewai httpx"""
import os
import httpx
from crewai.tools import tool

BASE = "https://api.tikdataapi.com"
HEADERS = {"x-api-key": os.environ["TIKDATAAPI_KEY"]}


@tool("Search TikTok videos")
def search_tiktok_videos(query: str, count: int = 12) -> str:
    """Search public TikTok videos, in the order of TikTok's own search. 1 credit per video."""
    r = httpx.get(f"{BASE}/v1/search/videos", params={"query": query, "count": count}, headers=HEADERS, timeout=60)
    return r.text


@tool("TikTok profile")
def tiktok_profile(username: str) -> str:
    """Public profile of one TikTok account by username. 1 credit."""
    r = httpx.get(f"{BASE}/v1/users/{username.lstrip('@')}", headers=HEADERS, timeout=60)
    return r.text
