"""UET Latest News Scraper (Page 1 only, timeout=4.0s, automatic local JSON cache).

Cào duy nhất trang 1 từ 2 chuyên mục chính thức của Trường ĐH Công nghệ - ĐHQGHN:
- https://uet.edu.vn/category/tin-tuc/tin-sinh-vien/
- https://uet.edu.vn/category/dao-tao/

Lấy tối đa 8–10 bài viết mới nhất (`title`, `date`, `url`, `summary`), tự động lưu cache ra
`data/demo/uet_latest_news_cache.json`. Khi mất mạng hoặc trang không phản hồi trong 4.0s,
tự động đọc lại từ bản cache gần nhất để không bao giờ gây lỗi khi demo trên lớp.
"""
from __future__ import annotations

import hashlib
import html as std_html
import json
import logging
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

import httpx

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None  # type: ignore[assignment]

from html.parser import HTMLParser

log = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CACHE_PATH = REPO_ROOT / "data" / "demo" / "uet_latest_news_cache.json"

UET_PAGE1_URLS: list[tuple[str, str]] = [
    ("Tin sinh viên", "https://uet.edu.vn/category/tin-tuc/tin-sinh-vien/"),
    ("Đào tạo", "https://uet.edu.vn/category/dao-tao/"),
]

UET_WP_REST_POSTS_URL = "https://uet.edu.vn/wp-json/wp/v2/posts?per_page=15&_embed=wp:term"

_EXCLUDED_NAV_PATHS = {
    "",
    "/gioi-thieu",
    "/tuyen-sinh",
    "/nghien-cuu-doi-moi",
    "/doi-song-sinh-vien",
    "/hop-tac-phat-trien",
    "/ba-cong-khai",
    "/lien-he",
    "/dao-tao",
}


def _is_excluded_nav_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        path = (parsed.path or "").rstrip("/").lower()
        return path in _EXCLUDED_NAV_PATHS
    except Exception:
        return False


def _strip_html_tags(raw_html: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", raw_html or "")
    return _clean_text(std_html.unescape(no_tags))


def _html_to_structured_text(raw_html: str, max_chars: int = 5000) -> str:
    """Convert WordPress post HTML into clean multi-paragraph text preserving lists and headings."""
    if not raw_html:
        return ""
    text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw_html)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</(p|div|h[1-6]|tr|blockquote|section)>", "\n", text)
    text = re.sub(r"(?i)<li[^>]*>", "\n• ", text)
    text = re.sub(r"(?i)</li>", "\n", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = std_html.unescape(text)
    lines: list[str] = []
    for raw_line in text.splitlines():
        cleaned = re.sub(r"[ \t\r\f\v]+", " ", raw_line).strip()
        if cleaned:
            lines.append(cleaned)
    joined = "\n".join(lines)
    if len(joined) > max_chars:
        joined = joined[: max_chars - 3].rstrip() + "..."
    return joined


def _extract_attachments(raw_html: str, article_url: str = "") -> list[dict[str, str]]:
    """Extract linked documents/PDFs/decisions inside a UET post body."""
    if not raw_html:
        return []
    attachments: list[dict[str, str]] = []
    seen: set[str] = set()
    for m in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw_html):
        href = _clean_text(std_html.unescape(m.group(1)))
        label = _strip_html_tags(m.group(2))
        if not href or href.startswith("#") or href.startswith("javascript:"):
            continue
        if href.startswith("/"):
            href = "https://uet.edu.vn" + href
        if href == article_url or href in seen or _is_excluded_nav_url(href):
            continue
        seen.add(href)
        attachments.append({
            "label": label or Path(urlparse(href).path).name or "Tài liệu đính kèm",
            "url": href,
        })
        if len(attachments) >= 8:
            break
    return attachments


def _compute_signature(articles: list[dict[str, Any]]) -> str:
    basis = "|".join(
        f"{a.get('url', '')}::{a.get('title', '')}::{a.get('date', '')}"
        for a in articles
    )
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]


def _parse_wp_rest_posts(items: Any) -> list[dict[str, str]]:
    """Parse live UET WordPress REST API posts (`/wp-json/wp/v2/posts?_embed=wp:term`)."""
    if not isinstance(items, list):
        return []
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for post in items:
        if not isinstance(post, dict):
            continue
        href = _clean_text(str(post.get("link") or ""))
        if not href or href in seen or _is_excluded_nav_url(href):
            continue
        title_obj = post.get("title") or {}
        raw_title = title_obj.get("rendered") if isinstance(title_obj, dict) else str(title_obj)
        title = _strip_html_tags(str(raw_title or ""))
        if len(title) < 8:
            continue

        excerpt_obj = post.get("excerpt") or {}
        raw_excerpt = excerpt_obj.get("rendered") if isinstance(excerpt_obj, dict) else str(excerpt_obj)
        summary = _strip_html_tags(str(raw_excerpt or ""))
        if summary == title:
            summary = ""
        if len(summary) > 260:
            summary = summary[:257].rstrip() + "..."

        content_obj = post.get("content") or {}
        raw_content_html = content_obj.get("rendered") if isinstance(content_obj, dict) else str(content_obj or "")
        full_content = _html_to_structured_text(str(raw_content_html or ""), max_chars=5000)
        attachments = _extract_attachments(str(raw_content_html or ""), article_url=href)
        if not summary and full_content:
            first_line = full_content.splitlines()[0]
            summary = first_line[:257].rstrip() + "..." if len(first_line) > 260 else first_line

        raw_date = _clean_text(str(post.get("date") or ""))
        date_str = "Mới cập nhật"
        if raw_date:
            try:
                dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                date_str = dt.strftime("%d/%m/%Y %H:%M") if (dt.hour or dt.minute) else dt.strftime("%d/%m/%Y")
            except ValueError:
                date_str = raw_date[:10]

        category = "Tin mới UET"
        embedded = post.get("_embedded")
        if isinstance(embedded, dict):
            term_groups = embedded.get("wp:term")
            if isinstance(term_groups, list):
                cat_names: list[str] = []
                for group in term_groups:
                    if not isinstance(group, list):
                        continue
                    for term in group:
                        if isinstance(term, dict) and term.get("taxonomy") == "category":
                            t_name = _strip_html_tags(str(term.get("name") or ""))
                            if t_name and t_name.lower() not in ("uncategorized", "api vnu"):
                                cat_names.append(t_name)
                if cat_names:
                    category = cat_names[0]

        seen.add(href)
        item_dict: dict[str, Any] = {
            "title": title,
            "date": date_str,
            "url": href,
            "summary": summary or f"Thông báo thuộc chuyên mục {category} từ cổng thông tin UET.",
            "category": category,
        }
        if full_content:
            item_dict["content"] = full_content
        if attachments:
            item_dict["attachments"] = attachments
        out.append(item_dict)
    return out

_DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8",
}


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


class _FallbackArticleParser(HTMLParser):
    """Lightweight stdlib HTMLParser fallback when BeautifulSoup4 is not installed."""

    def __init__(self) -> None:
        super().__init__()
        self.articles: list[dict[str, str]] = []
        self._in_article = False
        self._article_depth = 0
        self._cur: dict[str, Any] = {}
        self._capture_tag: Optional[str] = None
        self._capture_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_map = dict(attrs)
        cls = (attr_map.get("class") or "").lower()
        if tag == "article" or (tag in ("div", "li") and any(c in cls for c in ("post", "td_module_wrap", "entry-item", "news-item"))):
            if not self._in_article:
                self._in_article = True
                self._article_depth = 1
                self._cur = {"title": "", "url": "", "date": "", "summary": "", "raw_text": []}
                return
        if self._in_article:
            self._article_depth += 1
            if tag == "a" and not self._cur.get("url"):
                href = _clean_text(attr_map.get("href") or "")
                if href and not href.startswith("#"):
                    self._cur["url"] = href
                    self._capture_tag = "a"
                    self._capture_buf = []
            elif tag == "time" or any(c in cls for c in ("entry-date", "published", "post-date", "td-post-date")):
                self._capture_tag = "date"
                self._capture_buf = []
            elif tag == "p" or any(c in cls for c in ("entry-summary", "td-excerpt", "post-excerpt", "excerpt")):
                if not self._cur.get("summary"):
                    self._capture_tag = "summary"
                    self._capture_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_article:
            self._cur["raw_text"].append(data)
            if self._capture_tag:
                self._capture_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if not self._in_article:
            return
        if self._capture_tag == "a" and tag == "a":
            title = _clean_text("".join(self._capture_buf))
            if len(title) >= 8:
                self._cur["title"] = title
            else:
                self._cur["url"] = ""
            self._capture_tag = None
        elif self._capture_tag == "date" and tag in ("time", "span", "div"):
            d = _clean_text("".join(self._capture_buf))
            if d and not self._cur.get("date"):
                self._cur["date"] = d
            self._capture_tag = None
        elif self._capture_tag == "summary" and tag in ("p", "div", "span"):
            s = _clean_text("".join(self._capture_buf))
            if s and s != self._cur.get("title"):
                self._cur["summary"] = s
            self._capture_tag = None

        self._article_depth -= 1
        if self._article_depth <= 0:
            self._in_article = False
            if self._cur.get("title") and self._cur.get("url"):
                if not self._cur.get("date"):
                    m = re.search(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b", " ".join(self._cur["raw_text"]))
                    if m:
                        self._cur["date"] = m.group(1)
                self.articles.append(self._cur)


def _parse_articles_from_html(html: str, category: str, base_url: str) -> list[dict[str, str]]:
    """Extract articles (title, date, url, summary) from a WordPress category page-1 HTML."""
    if BeautifulSoup is None:
        parser = _FallbackArticleParser()
        parser.feed(html)
        out: list[dict[str, str]] = []
        seen: set[str] = set()
        for item in parser.articles:
            href = item["url"]
            if href.startswith("/"):
                href = "https://uet.edu.vn" + href
            if href in seen or _is_excluded_nav_url(href):
                continue
            seen.add(href)
            summary = item.get("summary") or f"Thông báo thuộc chuyên mục {category} từ cổng thông tin UET ({base_url})."
            if len(summary) > 260:
                summary = summary[:257].rstrip() + "..."
            out.append({
                "title": item["title"],
                "date": item.get("date") or "Mới cập nhật",
                "url": href,
                "summary": summary,
                "category": category,
            })
        return out

    soup = BeautifulSoup(html, "html.parser")
    articles: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    # Common WordPress / UET article container selectors
    containers = soup.select(
        "article, .post, .td_module_wrap, .entry-item, .news-item, .blog-post, .type-post"
    )
    if not containers:
        # Fallback: look inside main content area headings with links
        containers = soup.select("main .entry, #main .post, .site-main > div, .archive-list li")

    for block in containers:
        link_el = (
            block.select_one("h1 a, h2 a, h3 a, h4 a, .entry-title a, .td-module-title a, a.post-title")
            or block.select_one("a[href]")
        )
        if not link_el:
            continue

        title = _clean_text(link_el.get_text(" "))
        href = _clean_text(str(link_el.get("href") or ""))
        if not title or len(title) < 8 or not href or href.startswith("#"):
            continue
        if href.startswith("/"):
            href = "https://uet.edu.vn" + href
        if href in seen_urls or _is_excluded_nav_url(href):
            continue

        # Date extraction
        date_el = block.select_one(
            "time, .entry-date, .published, .td-post-date, .post-date, .date, .meta-date"
        )
        date_str = ""
        if date_el:
            date_str = _clean_text(date_el.get_text(" ")) or _clean_text(str(date_el.get("datetime") or ""))
        if not date_str:
            m_date = re.search(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b", block.get_text(" "))
            if m_date:
                date_str = m_date.group(1)

        # Summary extraction
        sum_el = block.select_one(
            ".entry-summary, .entry-content p, .td-excerpt, .post-excerpt, .excerpt, p"
        )
        summary = _clean_text(sum_el.get_text(" ")) if sum_el else ""
        if summary == title:
            summary = ""
        if len(summary) > 260:
            summary = summary[:257].rstrip() + "..."

        seen_urls.add(href)
        articles.append({
            "title": title,
            "date": date_str or "Mới cập nhật",
            "url": href,
            "summary": summary or f"Thông báo thuộc chuyên mục {category} từ cổng thông tin UET ({base_url}).",
            "category": category,
        })

    return articles


class UETLatestNewsScraper:
    """Scrapes page 1 of UET Student News & Academic Training pages with offline cache fallback."""

    def __init__(
        self,
        cache_path: Path | str | None = DEFAULT_CACHE_PATH,
        urls: list[tuple[str, str]] | None = None,
        timeout: float = 4.0,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.cache_path = Path(cache_path) if cache_path else DEFAULT_CACHE_PATH
        self._custom_urls = urls is not None
        self.urls = urls if urls is not None else list(UET_PAGE1_URLS)
        self.timeout = timeout
        self._http_client = http_client
        self._lock = threading.Lock()
        self._mem_cache: Optional[dict[str, Any]] = None

    def load_cache(self) -> dict[str, Any]:
        """Read cached articles from memory or disk; return empty payload if missing or unreadable."""
        if self._mem_cache and isinstance(self._mem_cache.get("articles"), list) and self._mem_cache["articles"]:
            return dict(self._mem_cache)
        if self.cache_path.is_file():
            try:
                data = json.loads(self.cache_path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("articles"), list):
                    arts = [
                        a for a in data["articles"]
                        if isinstance(a, dict) and not _is_excluded_nav_url(str(a.get("url") or ""))
                    ]
                    data["articles"] = arts
                    data["count"] = len(arts)
                    data.setdefault("signature", _compute_signature(arts))
                    return data
            except Exception as exc:
                log.warning("Failed to read UET news cache %s: %s", self.cache_path, exc)
        return {
            "fetched_at": None,
            "checked_at": None,
            "source": "cache_empty",
            "sources_checked": [u for _, u in self.urls],
            "signature": _compute_signature([]),
            "articles": [],
        }

    def save_cache(self, payload: dict[str, Any]) -> None:
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
            tmp_path = self.cache_path.with_suffix(self.cache_path.suffix + ".tmp")
            tmp_path.write_text(serialized, encoding="utf-8")
            tmp_path.replace(self.cache_path)
        except OSError as exc:
            log.warning("Could not persist UET news cache %s (returning in-memory data): %s", self.cache_path, exc)

    def scrape_latest(self, limit: int = 10) -> dict[str, Any]:
        """Fetch newest UET announcements (live WP REST feed + category page-1 HTML) and cache.

        If network access fails or yields 0 parsed articles, transparently falls back to cached data.
        """
        with self._lock:
            max_items = max(1, min(int(limit), 12))
            collected: list[dict[str, str]] = []
            seen_urls: set[str] = set()
            errors: list[str] = []
            sources_checked: list[str] = []

            should_close = False
            client = self._http_client
            use_live_wp_api = client is None and not self._custom_urls
            if client is None:
                client = httpx.Client(
                    timeout=self.timeout,
                    follow_redirects=True,
                    headers=_DEFAULT_HEADERS,
                )
                should_close = True

            now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

            try:
                if use_live_wp_api:
                    sources_checked.append(UET_WP_REST_POSTS_URL)
                    try:
                        resp_wp = client.get(UET_WP_REST_POSTS_URL, timeout=max(self.timeout, 4.5))
                        resp_wp.raise_for_status()
                        for art in _parse_wp_rest_posts(resp_wp.json()):
                            if art["url"] not in seen_urls:
                                seen_urls.add(art["url"])
                                collected.append(art)
                    except Exception as exc:
                        errors.append(f"WP REST API: {exc}")
                        log.info("UET WP REST scrape failed: %s", exc)

                if len(collected) < max_items:
                    for category, url in self.urls:
                        sources_checked.append(url)
                        try:
                            resp = client.get(url, timeout=self.timeout)
                            resp.raise_for_status()
                            parsed = _parse_articles_from_html(resp.text, category=category, base_url=url)
                            for art in parsed:
                                if art["url"] not in seen_urls:
                                    seen_urls.add(art["url"])
                                    collected.append(art)
                        except Exception as exc:
                            errors.append(f"{category}: {exc}")
                            log.info("UET scrape failed for %s: %s", url, exc)
            finally:
                if should_close:
                    client.close()

            if collected:
                articles = collected[:max_items]
                payload: dict[str, Any] = {
                    "fetched_at": now_iso,
                    "checked_at": now_iso,
                    "source": "live_scrape",
                    "sources_checked": sources_checked or [u for _, u in self.urls],
                    "count": len(articles),
                    "signature": _compute_signature(articles),
                    "articles": articles,
                }
                if errors and not use_live_wp_api:
                    payload["partial_errors"] = errors
                elif errors and len(articles) < max_items:
                    payload["partial_errors"] = errors
                self.save_cache(payload)
                return payload

            # Offline / error fallback -> read cached snapshot
            cached = self.load_cache()
            articles = list(cached.get("articles") or [])[:max_items]
            return {
                "fetched_at": cached.get("fetched_at"),
                "checked_at": now_iso,
                "source": "cache_fallback" if articles else "cache_empty",
                "sources_checked": sources_checked or [u for _, u in self.urls],
                "count": len(articles),
                "signature": _compute_signature(articles),
                "articles": articles,
                "fallback_reason": "; ".join(errors) if errors else "Không cào được bài viết mới — đang dùng dữ liệu cache.",
            }

    def get_latest_or_cached(
        self,
        limit: int = 10,
        max_age_seconds: Optional[float] = None,
    ) -> dict[str, Any]:
        """Return cached news if fresh, otherwise perform a live scrape attempt."""
        cached = self.load_cache()
        articles = list(cached.get("articles") or [])
        if articles:
            is_fresh = True
            if max_age_seconds is not None:
                stamp = cached.get("checked_at") or cached.get("fetched_at")
                if not stamp:
                    is_fresh = False
                else:
                    try:
                        dt = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
                        age = (datetime.now(timezone.utc) - dt.astimezone(timezone.utc)).total_seconds()
                        if age >= float(max_age_seconds):
                            is_fresh = False
                    except ValueError:
                        is_fresh = False
            if is_fresh:
                sliced = articles[:limit]
                return {
                    "fetched_at": cached.get("fetched_at"),
                    "checked_at": cached.get("checked_at") or cached.get("fetched_at"),
                    "source": cached.get("source") or "cache",
                    "sources_checked": cached.get("sources_checked") or [u for _, u in self.urls],
                    "count": len(sliced),
                    "signature": _compute_signature(sliced),
                    "articles": sliced,
                }
        return self.scrape_latest(limit=limit)

