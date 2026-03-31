import re
from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup


@dataclass
class BlogMeta:
    title: str | None = None
    summary: str | None = None
    source: str = "other"


def detect_source(url: str) -> str:
    if re.search(r"blog\.naver\.com|m\.blog\.naver\.com|naver\.me", url):
        return "naver_blog"
    if re.search(r"tistory\.com", url):
        return "tistory"
    return "other"


async def fetch_blog_meta(url: str) -> BlogMeta:
    source = detect_source(url)
    title: str | None = None
    summary: str | None = None

    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=10.0,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; YukjeonBot/1.0)",
            },
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        # Try og:title first, then <title>
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            title = str(og_title["content"]).strip()[:300]
        elif soup.title and soup.title.string:
            title = soup.title.string.strip()[:300]

        # Try og:description first
        og_desc = soup.find("meta", property="og:description")
        if og_desc and og_desc.get("content"):
            summary = str(og_desc["content"]).strip()[:500]
        else:
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                summary = str(meta_desc["content"]).strip()[:500]

    except Exception:
        # Non-critical: we just won't have metadata
        pass

    return BlogMeta(title=title, summary=summary, source=source)
