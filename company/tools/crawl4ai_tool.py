"""Crawl4AI 0.9.7 (Apache-2.0), set up from its own docs: BestFirstCrawlingStrategy ("recommended") with a KeywordRelevanceScorer reads the front page and
five more, then its LLMExtractionStrategy reads all six at once against our schema. docs.crawl4ai.com/core/deep-crawling, /extraction/llm-strategies"""
import asyncio, json
from common import FACTS, GATE, PAGES, QUESTION, WORDS, Technical, front, model, run
from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig, LLMConfig, LLMExtractionStrategy
from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer
async def look(website):
    start = front(website)
    if not start: return {"_pages": 0, "_why": "no address answers"}
    async with AsyncWebCrawler(config=BrowserConfig(headless=True, verbose=False)) as c:
        deep = BestFirstCrawlingStrategy(max_depth=1, include_external=False, max_pages=PAGES, url_scorer=KeywordRelevanceScorer(keywords=WORDS, weight=1.0))
        seen = await c.arun(start, config=CrawlerRunConfig(deep_crawl_strategy=deep, cache_mode=CacheMode.BYPASS, page_timeout=30000, check_robots_txt=True, verbose=False))
        seen = seen if isinstance(seen, list) else [seen]
        pages = [(r.url, str(r.markdown or "")) for r in seen if r.success and str(r.markdown or "").strip()]
        if not pages: return {"_pages": 0, "_why": (seen[0].error_message or "")[:200] if seen else ""}
        text = "\n\n".join(f"# Page {u}\n{t[:30000]}" for u, t in pages)
        ask = LLMExtractionStrategy(llm_config=LLMConfig(provider="openai/gemini-3.5-flash-lite", api_token="x", base_url=GATE + "/crawl4ai/v1"), schema=model().model_json_schema(), extraction_type="schema",
                                    instruction=f"The website is {website}. {QUESTION} Answer with one object.", apply_chunking=False, input_format="markdown", extra_args={"temperature": 0.0})
        r = await c.arun("raw:" + "<pre>" + text.replace("<", "&lt;") + "</pre>", config=CrawlerRunConfig(extraction_strategy=ask, cache_mode=CacheMode.BYPASS, verbose=False))
    try: d = json.loads(r.extracted_content or "[]")
    except ValueError: raise Technical("its answer is no JSON")
    d = d if isinstance(d, list) else [d]
    if any(x.get("error") is True for x in d): raise Technical(str(d)[:300])
    got = {}
    for x in d:
        for k in FACTS: got.setdefault(k, x.get(k)) if x.get(k) else None
    return {**got, "_pages": len(pages)}
if __name__ == "__main__": run("crawl4ai", lambda w: asyncio.run(asyncio.wait_for(look(w), 240)))
