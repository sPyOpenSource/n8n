"""
Hybrid Search: DuckDuckGo HTML scraping + local data search.
Production-ready with async, caching, rate limiting, and pluggable local backends.
"""
import asyncio
import hashlib
import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict
from typing import List, Optional, Callable, Awaitable, Any
from urllib.parse import quote_plus, urlparse, parse_qs, urlunparse

import httpx
from bs4 import BeautifulSoup


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source: str  # "web" | "local"
    score: float = 0.0
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def normalized_url(self) -> str:
        """Normalize URL for deduplication."""
        parsed = urlparse(self.url)
        # Remove tracking parameters
        tracking_params = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term',
                           'fbclid', 'gclid', 'ref', 'source', 'mc_cid', 'mc_eid'}
        query = parse_qs(parsed.query, keep_blank_values=True)
        filtered = {k: v for k, v in query.items() if k not in tracking_params}
        new_query = '&'.join(f"{k}={v[0]}" for k, v in filtered.items()) if filtered else ''
        return urlunparse((
            parsed.scheme.lower(),
            parsed.netloc.lower().replace('www.', ''),
            parsed.path.rstrip('/'),
            parsed.params,
            new_query,
            parsed.fragment
        ))


class LocalSearchBackend(ABC):
    """Abstract base for local search backends."""

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        pass

    @abstractmethod
    async def index(self, documents: List[dict]) -> None:
        """Index documents for search."""
        pass


class SQLiteFTSBackend(LocalSearchBackend):
    """SQLite FTS5 backend for local search."""

    def __init__(self, db_path: str = "search.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS documents USING fts5(
                title, content, url, metadata, tokenize='porter unicode61'
            )
        """)
        conn.commit()
        conn.close()

    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT title, content, url, metadata, bm25(documents) as rank "
            "FROM documents WHERE documents MATCH ? ORDER BY rank LIMIT ?",
            (query, limit)
        )
        results = []
        for row in cursor:
            results.append(SearchResult(
                title=row['title'],
                url=row['url'],
                snippet=row['content'][:300],
                source="local",
                score=1.0 / (1.0 + row['rank']),
                metadata=json.loads(row['metadata']) if row['metadata'] else {}
            ))
        conn.close()
        return results

    async def index(self, documents: List[dict]) -> None:
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        for doc in documents:
            conn.execute(
                "INSERT INTO documents (title, content, url, metadata) VALUES (?, ?, ?, ?)",
                (doc.get('title', ''), doc.get('content', ''), doc.get('url', ''),
                 json.dumps(doc.get('metadata', {})))
            )
        conn.commit()
        conn.close()


class MeilisearchBackend(LocalSearchBackend):
    """Meilisearch backend for local search."""

    def __init__(self, host: str = "http://localhost:8000", api_key: str = None, index_name: str = "documents"):
        self.client = httpx.AsyncClient(base_url=host, timeout=30.0)
        self.headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self.index_name = index_name

    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        resp = await self.client.post(
            f"/v1/chat/completions",
            json={"messages": [{"role": "user", "content": query}], "limit": limit},
            headers=self.headers
        )
        resp.raise_for_status()
        data = resp.json()
        results = []
        for hit in data.get('hits', []):
            results.append(SearchResult(
                title=hit.get('title', ''),
                url=hit.get('url', ''),
                snippet=hit.get('content', '')[:300],
                source="local",
                score=hit.get('_rankingScore', 0.0) / 100.0,
                metadata=hit.get('metadata', {})
            ))
        return results

    async def index(self, documents: List[dict]) -> None:
        # Meilisearch expects 'id' field
        docs_with_id = [{**d, 'id': d.get('id', hashlib.md5(d.get('url', '').encode()).hexdigest()[:16])}
                        for d in documents]
        resp = await self.client.post(
            f"/indexes/{self.index_name}/documents",
            json=docs_with_id,
            headers={**self.headers, "Content-Type": "application/json"}
        )
        resp.raise_for_status()


class DuckDuckGoScraper:
    """Async DuckDuckGo Lite scraper (lite.duckduckgo.com) with rate limiting and caching.
    The lite version doesn't require JavaScript and avoids CAPTCHAs.
    """

    BASE_URL = "https://lite.duckduckgo.com/lite/"

    def __init__(
        self,
        rate_limit: float = 0.5,  # requests per second
        cache_ttl: int = 3600,    # seconds
        timeout: float = 15.0
    ):
        self.rate_limit = rate_limit
        self.cache_ttl = cache_ttl
        self.timeout = timeout
        self._last_request = 0.0
        self._cache = {}
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            follow_redirects=True
        )

    async def _rate_limit_wait(self):
        now = time.time()
        min_interval = 1.0 / self.rate_limit if self.rate_limit > 0 else 0
        elapsed = now - self._last_request
        if elapsed < min_interval:
            await asyncio.sleep(min_interval - elapsed)
        self._last_request = time.time()

    def _cache_key(self, query: str) -> str:
        return hashlib.sha256(query.encode()).hexdigest()[:16]

    def _get_cached(self, query: str) -> Optional[List[SearchResult]]:
        key = self._cache_key(query)
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry['timestamp'] < self.cache_ttl:
                return entry['results']
            else:
                del self._cache[key]
        return None

    def _set_cache(self, query: str, results: List[SearchResult]):
        key = self._cache_key(query)
        self._cache[key] = {'timestamp': time.time(), 'results': results}

    async def search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        # Check cache first
        cached = self._get_cached(query)
        if cached is not None:
            return cached[:max_results]

        await self._rate_limit_wait()

        try:
            resp = await self._client.post(self.BASE_URL, data={"q": query})
            resp.raise_for_status()
        except httpx.HTTPError as e:
            raise RuntimeError(f"DuckDuckGo Lite request failed: {e}")

        results = self._parse_lite_html(resp.text, max_results)
        self._set_cache(query, results)
        return results

    def _parse_lite_html(self, html: str, max_results: int) -> List[SearchResult]:
        """Parse DuckDuckGo Lite HTML table structure.
        
        Structure:
        <table border="0">
          <tr>  <!-- result number + title/link -->
            <td valign="top">1.&nbsp;</td>
            <td><a rel="nofollow" href="..." class='result-link'>Title</a></td>
          </tr>
          <tr>  <!-- snippet -->
            <td>&nbsp;&nbsp;&nbsp;</td>
            <td class='result-snippet'>Snippet text...</td>
          </tr>
          <tr>  <!-- URL display -->
            <td>&nbsp;&nbsp;&nbsp;</td>
            <td><span class='link-text'>domain.com/path</span></td>
          </tr>
        </table>
        """
        soup = BeautifulSoup(html, "html.parser")
        results = []

        # Find all tables with border="0" - results are in these
        tables = soup.find_all("table", border="0")
        
        for table in tables:
            rows = table.find_all("tr")
            i = 0
            while i < len(rows) and len(results) < max_results:
                # Look for title row: has a link with class 'result-link'
                title_row = rows[i]
                title_link = title_row.select_one("a.result-link")
                
                if title_link:
                    title = title_link.get_text(strip=True)
                    url = title_link.get("href", "")
                    
                    # Next row should be snippet
                    snippet = ""
                    if i + 1 < len(rows):
                        snippet_row = rows[i + 1]
                        snippet_cell = snippet_row.select_one("td.result-snippet")
                        if snippet_cell:
                            snippet = snippet_cell.get_text(strip=True)[:300]
                    
                    # Clean DDG redirect URLs
                    if url.startswith("//duckduckgo.com/l/?uddg="):
                        from urllib.parse import unquote
                        url = unquote(url.split("uddg=")[1].split("&")[0])
                    elif url.startswith("/l/?uddg="):
                        from urllib.parse import unquote
                        url = unquote(url.split("uddg=")[1].split("&")[0])

                    if url.startswith(("http://", "https://")):
                        results.append(SearchResult(
                            title=title,
                            url=url,
                            snippet=snippet,
                            source="web"
                        ))
                    
                    # Skip snippet row and URL display row
                    i += 3
                else:
                    i += 1

        return results

        return results

    async def close(self):
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()


class HybridSearch:
    """Combines web search (DuckDuckGo) with local search backend."""

    def __init__(
        self,
        local_backend: LocalSearchBackend,
        web_weight: float = 0.6,
        local_weight: float = 0.4,
        rate_limit: float = 0.5,
        cache_ttl: int = 3600
    ):
        self.local_backend = local_backend
        self.web_weight = web_weight
        self.local_weight = local_weight
        self.scraper = DuckDuckGoScraper(rate_limit=rate_limit, cache_ttl=cache_ttl)

    async def search(
        self,
        query: str,
        max_results: int = 10,
        web_max: int = None,
        local_max: int = None
    ) -> List[SearchResult]:
        web_max = web_max or max_results
        local_max = local_max or max_results

        # Run web and local search in parallel
        web_task = asyncio.create_task(self.scraper.search(query, web_max))
        local_task = asyncio.create_task(self.local_backend.search(query, local_max))

        web_results, local_results = await asyncio.gather(web_task, local_task)

        # Score results
        for i, r in enumerate(web_results):
            r.score = self.web_weight * (1.0 - i / max(len(web_results), 1))

        for i, r in enumerate(local_results):
            r.score = self.local_weight * (1.0 - i / max(len(local_results), 1))

        # Merge and deduplicate by normalized URL
        seen = set()
        merged = []
        for r in sorted(web_results + local_results, key=lambda x: -x.score):
            norm_url = r.normalized_url
            if norm_url not in seen:
                seen.add(norm_url)
                merged.append(r)

        return merged[:max_results]

    async def index_local(self, documents: List[dict]) -> None:
        """Index documents into local backend."""
        await self.local_backend.index(documents)

    async def close(self):
        await self.scraper.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()


# --- Convenience Functions ---

async def create_hybrid_search(
    backend: str = "sqlite",
    **backend_kwargs
) -> HybridSearch:
    """Factory function to create HybridSearch with specified backend."""
    backends = {
        "sqlite": SQLiteFTSBackend,
        "meilisearch": MeilisearchBackend,
    }
    if backend not in backends:
        raise ValueError(f"Unknown backend: {backend}. Options: {list(backends.keys())}")

    local_backend = backends[backend](**backend_kwargs)
    return HybridSearch(local_backend=local_backend)


# --- CLI / Demo ---

async def demo():
    """Run a demo with dummy local data."""
    # Sample local documents
    local_docs = [
        {
            "id": "1",
            "title": "Internal API Documentation",
            "url": "https://internal.company.com/api/docs",
            "content": "REST API reference for user management, authentication, and data endpoints. "
                       "Includes rate limits, error codes, and example requests.",
            "metadata": {"department": "engineering", "version": "v2"}
        },
        {
            "id": "2",
            "title": "Python Async Best Practices",
            "url": "https://internal.company.com/wiki/python-async",
            "content": "Guide to asyncio, aiohttp, and async patterns. Covers connection pooling, "
                       "timeouts, retry logic, and structured concurrency with TaskGroup.",
            "metadata": {"department": "engineering", "tags": ["python", "async"]}
        },
        {
            "id": "3",
            "title": "Deployment Checklist",
            "url": "https://internal.company.com/wiki/deploy-checklist",
            "content": "Pre-deployment checklist: tests, migrations, feature flags, monitoring, "
                       "rollback plan, and stakeholder sign-off.",
            "metadata": {"department": "devops"}
        },
    ]

    # Create hybrid search with dummy backend
    hybrid = await create_hybrid_search("dummy", documents=local_docs)

    try:
        queries = [
            "python async http client",
            "API authentication",
            "deployment checklist production"
        ]

        for query in queries:
            print(f"\n{'='*60}")
            print(f"Query: {query}")
            print(f"{'='*60}")

            results = await hybrid.search(query, max_results=5)

            for i, r in enumerate(results, 1):
                print(f"\n{i}. [{r.source.upper()}] {r.title} (score: {r.score:.3f})")
                print(f"   URL: {r.url}")
                print(f"   Snippet: {r.snippet[:150]}...")
                if r.metadata:
                    print(f"   Metadata: {r.metadata}")

    finally:
        await hybrid.close()


if __name__ == "__main__":
    asyncio.run(demo())