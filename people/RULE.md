# Who runs this company? The rule of the test of 29 December 2026
Written 2026-12-28 23:11 UTC, changed at 23:18 UTC (see the end) and hashed before any company was drawn. The companies are drawn with the randomness of drand round **6768990** (default network, made public at 23:32:00 on 28 December 2026 UTC), which does not exist yet. Nothing below is changed after that; what has to go another way is written in DEVIATIONS.md with its time. The result is reported whatever it is.

**The question:** given only a company's website address, name the person who runs it today.

**Who runs the test:** Sumora, which made two of the tools (Sumora Free API and whorunsit) and sells one of them. That is a conflict of interest. So the rule, the draw, the programs, the readers' brief and every vote are open.

## The tools
Every tool gets the website address and nothing else, and may name one person.

| | what it is | version | how we ask it |
|-|-|-|-|
| `sumora` | the finder of the Sumora Free API, open source, ours | people-api 2645fa3 (its newest state, 4726327, has the same finder) | as it comes, Linkup as the search |
| `whorunsit` | open source, ours | 0.1.1 from PyPI | as it comes; it uses no web search |
| `ceo-finder` | CEO Finder, open source, made for this very question | 5ee0ca2, its newest state | its own function, website in |
| `scrapegraphai` | ScrapeGraphAI, open source | 2.3.1 | SearchGraph, default settings |
| `local-deep-research` | Local Deep Research, open source research agent | 2.1.1 | quick_summary(), default settings and strategy |
| `treg` | Treg, people search, a service | API of today | as in our test of 28 December, without three of its sources (see the end) |

- The exact calls are in `tools/<name>/ask.py`; the words of the question for tools that take any question are in `tools/adapter.py`.
- **The same model for all open-source tools:** gemini-3.5-flash-lite with the least thinking, at Google Cloud. Everything else about the model is left as each tool sets it.
- **The same search for all open-source tools that search:** Linkup (depth standard, 10 results, up to 1,800 letters of each). Those tools know SearXNG, not Linkup, so a small program stands between and answers in SearXNG's form (`people/setup/gateway.py`). We first tried SearXNG itself, the free default of these tools: from our server its search engines refused us or sent nonsense within minutes. A test with that would have measured the broken search, not the tools. SearXNG's second page of results is always empty here, because Linkup has none.
- The same words sent to the search by two tools are asked once and both get the same results.
- A tool that writes prose instead of the JSON it is asked for gets its name read out of that prose by the same small model, by the same words (`read_answer`).
- Websites that forbid automatic reading (LinkedIn, X, Facebook, Instagram, Reddit, Shopify, G2, Capterra, Trustpilot) are never opened, for any tool: the network of the test leads them nowhere. What a search result shows of them stays. ScrapeGraphAI breaks off when one page cannot be opened, so for it such results are left out and the next one moves up.
- Pilots: the set-up was tried on three companies of older tests. Nothing was tuned on this draw.

## How they are asked
All five open-source tools run on the same computer (a server in the USA, busy with other work too) and are asked about one company in turn before the next company comes; each time another tool goes first. Treg is asked by a second line on the same computer at the same time, in the same order of companies.
One try. Again only after a technical error (two more tries, the same for all). A tool that fails three times has named nobody. An empty answer is an answer.
Seconds are counted on that computer, without the starting of the program.

## The companies
draw.py puts 60 companies in an order: 40 from People Data Labs' free company dataset (five groups of countries, each 5 small, 2 middle, 1 large) and 20 winners of EU public tenders (11, 5, 4), out of the 10,700 of pool.csv. Every company of an earlier test of ours is taken out of the pool. Nobody looks at a website beforehand; dead ones stay in.
**How many are asked:** as many as our searches reach. We have 350 for this test, pilots included. Before each company we look at what is used; at 275 we stop. So the number of companies does not depend on who is right. Only these companies count.
**Treg** is asked in the drawn order until our credit there is down to 3.6 cents (we buy none). It is compared with the others only on the companies it was asked about.

## Who is right
Readers are language models (Claude Opus). They get one shuffled list with company, website, country, size and one name, and look each name up themselves in public sources by BRIEF.md. They are not told that tools are compared, nor how many names are planted. In the list: 12 planted wrong names (people of other companies of this test) and 8 names known to be right (both readers said yes in the test of 28 December).
- Two readers for each name, each alone. Both yes is right, both no is wrong. Anything else goes to a third reader, who is not told why; then two equal answers of three decide, otherwise "unsettled".
- A reader who says yes to 2 or more planted names, or no to 3 or more known right ones, is replaced and that part is read again.
- Two tools that name the same person share the verdict. Nobody looks at a name before the readers are done.

## What is counted
Main number: **right names out of all companies asked.** Next to it: wrong, unsettled, nobody, seconds, cost. 95% ranges by Wilson; pairs by McNemar's exact test, two-sided. Hardest case for us: every unsettled name of another tool counts as right and none of ours. We say "better" only if we also win that one with p < 0.05.
Costs are not the same thing: for a service what a customer is charged, for an open-source tool the model and the searches at list prices ($0.30 and $2.50 for a million tokens read and written, $0.005 a search).

## What is published
Counts, companies, votes, and right, wrong, unsettled or nobody for each tool and company. No names of people, no rows of other services.

## Changed before the draw
At 23:11 UTC this rule was hashed with Monid in it and with round 6768966. Before that round existed we read the terms of FuseAI, the source Monid's people search leans on ([terms](https://fuseai.com/legal/terms-of-service) of 1 July 2026: "Use automated systems or scripts to extract content from the Services" is not allowed, and its data are for "legitimate internal business activities"). That can be read as no to a public test, so Monid is not asked. For the same reason one source of Treg, QuickEnrich ("bots or other automated methods" are not allowed), is left out, and GetLeads.io, of which we found no terms; LeadMagic, which forbids benchmarks, was out already. That can make Treg find less than it does for its customers. Nothing else changed, but the rule got a new round, so that no company could be known.
