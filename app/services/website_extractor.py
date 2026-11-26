import httpx
from bs4 import BeautifulSoup
from app.config import settings

class WebsiteFetchError(Exception):
    pass

async def extract_website(url: str) -> dict:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; WebsiteAnalysisBot/1.0)",
        "Accept": "text/html,application/xhtml+xml",
    }
    timeout = httpx.Timeout(settings.request_timeout_seconds)
    try:
        async with httpx.AsyncClient(
            timeout=timeout, follow_redirects=False, headers=headers
        ) as client:
            response = await client.get(url)
    except httpx.TimeoutException:
        raise WebsiteFetchError("The website took too long to respond.")
    except httpx.HTTPError as exc:
        raise WebsiteFetchError(str(exc))

    if response.status_code in (301, 302, 303, 307, 308):
        raise WebsiteFetchError(
            "The website redirected the request. Submit its final HTTPS URL directly."
        )
    if response.status_code >= 400:
        raise WebsiteFetchError(f"Website returned HTTP {response.status_code}.")
    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
        raise WebsiteFetchError("The URL did not return an HTML page.")

    soup = BeautifulSoup(response.text, "html.parser")
    for node in soup(["script", "style", "noscript", "svg", "nav", "footer", "header"]):
        node.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    description_tag = soup.find("meta", attrs={"name": "description"})
    description = description_tag.get("content", "").strip() if description_tag else ""
    h1 = [x.get_text(" ", strip=True) for x in soup.find_all("h1")[:8]]
    headings = [x.get_text(" ", strip=True) for x in soup.find_all(["h2", "h3"])[:30]]
    text = " ".join(soup.stripped_strings)
    text = " ".join(text.split())[:settings.max_page_chars]

    if len(text) < 80:
        raise WebsiteFetchError("Not enough readable page content was found.")

    return {
        "url": url,
        "title": title,
        "meta_description": description,
        "h1": h1,
        "headings": headings,
        "text": text,
    }
