"""GPT Researcher 0.18.1 (Apache-2.0, github.com/assafelovic/gpt-researcher, commit 4ba90d3): a short research question of one line, because it also searches the web with it; the
common question is the prompt of its report (write_report(custom_prompt=...)). Everything else at its defaults (3 sub-questions, so up to 4 different searches for a company), with the common search through its "custom" retriever and the common model in all three places.
Runs in its own environment, without any key: search and model come through the gateway."""
import asyncio, json, os, sys
import common as c

def main(website, until, days, line):
    w = c.Window(until, int(days))
    m = f"openai:{c.MODEL}"
    os.environ |= {"RETRIEVER": "custom", "RETRIEVER_ENDPOINT": c.gate(line, "search"), "OPENAI_BASE_URL": c.gate(line, "v1"), "OPENAI_API_KEY": "none", "FAST_LLM": m, "SMART_LLM": m, "STRATEGIC_LLM": m, "LANGCHAIN_TRACING_V2": "false"}
    from gpt_researcher import GPTResearcher
    async def go():
        r = GPTResearcher(query=f"What happened at the company {website} from {w.since} to {w.until}? News, press releases and announcements about it", report_type="research_report", verbose=False)
        await r.conduct_research(); return await r.write_report(custom_prompt=c.question(website, w))
    print("\n@@REPORT@@" + json.dumps(asyncio.run(go())))
if __name__ == "__main__": main(*sys.argv[1:])
