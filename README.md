# Which tool finds it, given only a company's website?

**[See it as a page](https://trysumora.com/benchmark)** · blind tests by Sumora · December 2026

| Question | Tests | Folder |
|---|---|---|
| Who runs this company? | 28 December, 79 companies; 29 December, 30 new companies | [`people/`](people) |
| What does it do, where, since when, how big? | 28 December, 60 companies, 420 facts | [`company/`](company) |
| What happened there lately? | 29 December, 36 companies, [the rule was public before the draw](FROZEN-2026-12-29.md) | [`signals/`](signals) |

**We made these tests and one of the tools in them is ours.** So don't take our word for it. The rule, the draw, the adapters and every vote are here. One command counts everything again, and you can run your own test, with your own tool, by the same steps.

## Who runs this company? 29 December
Every tool got a website address and nothing else, and was asked once. All open-source tools used the same small model and the same web search.

| | asked | right | wrong | named nobody | half of the answers within | cost for one company |
|---|---|---|---|---|---|---|
| **[Sumora Free API](https://github.com/Sumora/people-api)**, the finder, ours, open source | 30 | **23** (59 to 88%) | 2 | 5 | 6.0 s | 1.08 cents |
| **[Local Deep Research](https://github.com/LearningCircuit/local-deep-research)**, open source | 30 | **22** (56 to 86%) | 3 | 5 | 8.5 s | 1.84 cents |
| **[CEO Finder](https://github.com/Aboodseada1/CEO-Finder)**, open source | 30 | 17 (39 to 73%) | 10, and 1 not settled | 2 | 2.6 s | 0.89 cents |
| **[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai)**, open source | 30 | 11 (22 to 54%) | 3 | 16 | 6.3 s | 1.21 cents |
| **[whorunsit](https://github.com/Sumora/whorunsit)**, ours, open source, no web search | 30 | 10 (19 to 51%) | 3 | 17 | 7.8 s | 0.04 cents |

In brackets: where the true share lies with 95% certainty. The cost is what the model and the searches cost by their price lists, not what a service charges.

**Treg**, a service, was asked about only the first 9 of these companies, because our credit there ended: 2 right, 3 wrong, 4 times nobody. On the same 9 our finder was right 8 times and Local Deep Research 9 times. Nine companies are too few for a ranking, and three of Treg's sources were left out because of their terms.
**Monid** is in the first round and not in this one, because we read the terms of FuseAI, the source behind its people search, only before the second round. They say nothing about tests, but they do not allow "automated systems or scripts", so we left it out to be safe.

### Where we lose
- **Local Deep Research is as good as we are.** It is a general research agent, free, and not even made for this question. It was right on 3 companies where we were not, we on 4 where it was not.
- **CEO Finder is quicker and costs less than ours.** We alone were right on 6 companies, it on none. But if its one doubtful name counts as right, that lead is no longer certain (p = 0.06), so by our own rule we do not say "better".
- **We were not right on 7 of 30.** Five times we named nobody, twice a wrong person. Both wrong names carried our word "likely"; only 4 of 6 "likely" names were right. All 19 "sure" ones were.
- **whorunsit**, our free tool, named nobody on more than half of the companies, and 3 of its 13 names were wrong.

What does hold: our finder was right more often than ScrapeGraphAI (12 companies to none, p = 0.0005, also in the hardest case).

### What this cannot tell you
- **30 companies are few.** We drew 60; our searches ended after 30.
- We chose the model and the search, and they are the ones our finder was built with. Another model could change the order.
- These open-source tools normally search with SearXNG. From our server its search engines refused us, so every tool got Linkup.
- The readers were AI models. Of 12 wrong names planted among the others they called none right (11 wrong, 1 not settled). Of 8 names known to be right they called none wrong (7 right, 1 not settled).
- The fingerprint of the rule was public only after the draw at 23:32 UTC. Our [time stamp file](people/FROZEN.sha256.ots) does not close that gap: its servers say 23:18 by their own clocks, but the Bitcoin proof is of 23:47.

[The rule](people/RULE.md) · [everything that went another way](people/DEVIATIONS.md) · [the votes](people/votes.csv) · [the first round, 28 December, with 79 companies](people/2026-12-28)

## What are the facts about this company? 28 December
60 companies, seven facts each: what it does, industry, country, town, year founded, size, registered name. All open-source tools used the same small model.

| | asked | right facts | wrong | not settled | said nothing | half of the answers within | cost for one company |
|---|---|---|---|---|---|---|---|
| **[Sumora Free API](https://github.com/Sumora/people-api)**, the company finder, ours, open source | 60 | **281** of 420 (67%) | 7 | 6 | 126 | 5.8 s | 0.30 cents |
| **[Crawl4AI](https://github.com/unclecode/crawl4ai)**, open source | 60 | **247** (59%) | 12 | 3 | 158 | 10.4 s | 0.51 cents |
| **[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai)**, open source | 60 | 222 (53%) | 12 | 4 | 182 | 9.6 s | 0.54 cents |
| **[People Data Labs, Free Company Dataset](https://docs.peopledatalabs.com/docs/free-company-dataset)**, open data, copy of July 2025 | 60 | 151 (36%) | 24 | 21 | 224 | | free |
| **[Crawl4AI Cloud](https://crawl4ai.com)**, a service | 56 | 139 of 392 (36%) | 8 | 3 | 242 | 1.2 s | 0.06 cents (its price) |
| **[Overture Maps](https://docs.overturemaps.org/guides/places/)**, open data | 60 | 81 (19%) | 26 | 2 | 311 | | free |
| **[fire-enrich](https://github.com/firecrawl/fire-enrich)** with self-hosted Firecrawl, open source | 35 | 47 of 245 (19%) | 10 | 3 | 185 | 22 s | 2.82 cents |
| The same small model alone, as a yardstick | 60 | 102 (24%) | 24 | 5 | 289 | 0.8 s | 0.03 cents |

Overture and People Data Labs do not hold all seven kinds of facts. Our finder had more right facts than every other tool here, also when every unsettled fact goes against us. Over Crawl4AI that is just beyond chance (p = 0.02).

### Where we lose
- **On websites that open we are not ahead.** At the 51 companies whose website Crawl4AI could open, we have 250 right facts and it has 247. At the 42 where ScrapeGraphAI gave any fact, it has 222 and we have 220. Our lead comes from websites that they could not read, mostly through our web search. With a search beside them they might do as well.
- **Size:** we give the right size for 4 of 60 companies, the free People Data Labs file for 23.
- **Crawl4AI Cloud** answers faster and costs less.
- **We say nothing on 126 of 420 facts.**

### What this cannot tell you
- fire-enrich is written for much bigger models than the one used here. This is no verdict on it.
- We repaired three faults in our own set-up of other tools after the draw and asked those companies again. That could only help them; without it ScrapeGraphAI would have 210 and fire-enrich 44.
- The readers were AI models, and their web searches ran out on the way. They caught all 54 planted wrong values and confirmed 29 of 30 known right ones.
- The fingerprint of this rule, too, was public only after the draw.

[The rule](company/RULE.md) · [everything that went another way](company/DEVIATIONS.md) · [the votes](company/votes.csv) · `cd company && python3 count.py` counts everything again

## What happened at this company lately? 29 December
36 companies, the 31 days up to 29 December. An event counts as right only if it is this company, it really happened, it became public in these days, and its day is right. Everybody together found 63 true events, at 17 of the 36 companies.

| | right events | wrong | found, of all 63 | right, of what it says | companies with a right event | half of the answers within | cost for one company |
|---|---|---|---|---|---|---|---|
| **[One web search and a small model](signals/tools/plain.py)**, a few lines of code | **23** | 18 | 37% (23 to 54) | 56% (41 to 70) | 10 | 5.1 s | 0.63 cents |
| **[smolagents](https://github.com/huggingface/smolagents)**, open source | 17 | 13 | 27% (12 to 46) | 57% (39 to 73) | 8 | 11.2 s | 1.31 cents |
| **[GPT Researcher](https://github.com/assafelovic/gpt-researcher)**, open source | 16 | 22 | 25% (14 to 40) | 42% (28 to 58) | 8 | 13.9 s | 2.06 cents |
| **[Sumora Free API](https://github.com/Sumora/people-api)**, the signal finder, ours, open source | **8** | 1 | 13% (6 to 21) | 89% (57 to 98) | 6 | 9.1 s | 0.56 cents |
| **[GDELT](https://www.gdeltproject.org/)**, open data, plus a small model | 7 | 3 | 11% (0 to 24) | 70% (40 to 89) | 2 | | 0.04 cents |
| **[Context.dev](https://docs.context.dev/api-reference/news/search)**, a service, plus a small model | 3 | 0 | 5% (0 to 9) | 100% (44 to 100) | 3 | 6.3 s | 0.07 cents |
| A search by hand with far more time, as a yardstick | 41 | 0 | 65% | | 14 | | |

### Where we lose
- **We miss most of the news.** One plain web search with a small model behind it found 23 of the 63 events, we found 8 (p = 0.03).
- We said nothing about 29 of the 36 companies, and 10 of those had news.
- smolagents and GPT Researcher found more too. With 36 companies that could still be chance.

What we do say was right 8 times out of 9. That looks better than the 56% of the plain search, but nine events are too few to prove it.

### What this cannot tell you
- Three companies carry most of the events. Without any one of them the lead of the plain search stays, but p rises to about 0.06.
- The readers were AI models and ran out of web searches, so old news was harder to notice than planned, for every tool alike. They caught all 20 planted errors.
- The numbers of GDELT and Context.dev are those of their articles plus a small model that picks the events.

[The rule](signals/RULE.md) · [everything that went another way](signals/DEVIATIONS.md) · [the votes](signals/votes.csv) · `cd signals && python3 score.py` counts everything again. One line of its list of frozen files is private: the companies we had used before. Only its hash is public.

## Count it again
Python 3.10 or newer, nothing to install:
```
python3 bench.py score --question people        # counts the votes again
(cd company && python3 count.py)                # the same for the company facts
(cd signals && python3 score.py)                # and for the events
(cd people && python3 draw.py)                  # draws the companies again
shasum -a 256 -c people/FROZEN.sha256           # from the main folder: are these the files that were frozen?
(cd company && shasum -a 256 -c FROZEN.sha256)
python3 -m unittest discover tests              # checks all of it
```

## Run it yourself
```
python3 bench.py tools                          # which tools there are, and what each one needs
pip install whorunsit==0.1.1                    # this one needs only a key for a model: GEMINI_API_KEY
python3 bench.py run   --tool whorunsit --question people --companies people/companies.csv --out my --first 10
python3 bench.py judge --question people --companies people/companies.csv --out my
python3 bench.py score --question people --companies people/companies.csv --out my
```
- **run** asks one tool, or several in turn with `--tool a,b,c`. Your keys come from environment variables; nothing is sent to us.
- **judge** makes one shuffled list of all names, with wrong ones planted in it. Give it to people, or to any AI model that can search the web:
  `BENCH_READER='claude -p --model opus --allowedTools WebSearch,WebFetch' python3 bench.py judge ... --read`
- **score** counts. The names stay in `my/raw` and `my/judging`; please do not publish those two folders.
- Tools that want SearXNG: give them your own, or start `LINKUP_API_KEY=... python3 door.py`, a small door that looks like SearXNG and asks Linkup.
- Take companies of your own, or draw new ones from `people/pool.csv`: a tool that was tuned on these 30 proves nothing on them.
- How we ran all tools in closed containers: [`people/setup/`](people/setup).

## Add your tool
One file with one function: website in, answer with its source out. See [CONTRIBUTING.md](CONTRIBUTING.md). A new tool gets its numbers in the next test, on companies that nobody knows yet.

## Think a verdict is wrong?
Open an issue with the website and a public source. If you are right, we correct it here and keep the old number visible. **If one of these tools is yours and you would have set it up differently, tell us how, and we will run it that way in the next test.**

## What is not in here
Names of people, and the answers of other services: only right, wrong, not settled or nobody. Some tools are missing because their terms forbid such a test, or because they would need an account that we do not have.

Company data: People Data Labs, CC BY 4.0; the EU's Tenders Electronic Daily; OpenStreetMap, ODbL, © OpenStreetMap contributors; Wikidata, CC0; the EU's CORDIS, CC BY 4.0. Code: MIT.
