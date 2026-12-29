"""GPT Researcher: its own way, conduct_research() and then write_report(), with its default settings and SearXNG as the search (RETRIEVER=searx)."""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve, question, form, read_answer
from gpt_researcher import GPTResearcher


async def research(words, wish):
    it = GPTResearcher(query=words, report_type="research_report", verbose=False)
    await it.conduct_research()
    return await it.write_report(custom_prompt=wish), list(it.get_source_urls())


def ask(kind, website):
    text, pages = asyncio.run(research(question(kind, website), question(kind, website) + " " + form(kind)))
    return dict(read_answer(text), pages=len(pages))


serve(ask)
