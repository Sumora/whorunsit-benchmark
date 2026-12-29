# What does this company do, where is it, how old, how big? The rule, written before any company was drawn
Written: 2026-12-28 23:26:24 UTC. The companies are drawn with the randomness of drand round **6769007** (public, default network), which appears at 23:40:30 UTC and does not exist yet. Nothing below is changed after that; what has to deviate stands in DEVIATIONS.md with its time. The result is reported whatever it is.

**The question:** given only a company's website, tell seven facts about the company.
**Who runs the test:** Sumora, which makes one of the tools. That is a conflict of interest. So the rule, the draw, the code of the count, the readers' brief and every verdict can be checked.

## The seven facts
| fact | what is right |
|---|---|
| what | a true sentence that tells what the company mainly does |
| industry | a fair label of the main business; narrower, broader and other words for the same trade are right; a label that fits nearly any company is wrong |
| country | country of the head office |
| town | town of the head office; its district, suburb or the bigger town it belongs to are right |
| founded | the year that the company or a good source gives; where good sources differ, each of them |
| size | number of employees in steps (1-10, 11-50, 51-200, 201-500, 501-1000, 1001-5000, 5001 or more); right when a good source of the last three years gives a number in this step |
| legal_name | the registered name with its legal form |

The full words that the readers get are in BRIEF.md. A fact is in the test only because at least two tools offer it. Not compared: e-mail, phone, street, register number, everyday name.
Numbers of employees are turned into the steps by code (values.py): a range by its middle, "1000+" by the next number. Country codes become country names. Nothing else is changed in an answer.

## What is counted (score.py)
**Main number: right facts out of all facts** (60 companies x 7). A missing answer counts as "nothing": not right, but not wrong either. A fact that a tool does not offer counts as nothing too, because its user goes without it.
Always shown next to it: wrong, not settled, nothing; the share of the given answers that is right; and the share right **of the facts that the tool offers**, so that data without a legal name is not made to look worse than it is. Each fact is also shown alone.
- 95% ranges: Wilson for the facts, and one that draws whole companies again and again, because the facts of one company hang together. The wider one is the honest one.
- Pairs: an exact test over companies (the signs of the differences are turned), and McNemar over single facts beside it. We say that a tool finds more than another only when p < 0.05 in the test over companies.
- Hardest case against us: every unsettled answer of the other tool counts as right, ours as not right. We say "better" only if we win that one too with p < 0.05.
- Several pairs are looked at. The pairs of Sumora with each other tool are all reported, also the lost ones; no other pair is picked out afterwards.
- Time: seconds for one company, one after the other. Open data has none (one read of the file answers for all).
- Cost: for a service its price, for open source and for us what the model and the search cost by the price lists ($0.30 and $2.50 for a million tokens, half a cent a search). These are not the same thing and stand apart. Computers are not counted.

## The tools
All get the website and nothing else, all within the same hour, one company after the other, one try; a second try only after a technical error (the tool itself broke; a website that cannot be read is no such thing). Our tool and the open-source tools run on the same computer (Google Cloud, Ohio), in one network without a way to LinkedIn, X, Facebook and the like. Each begins at another place of the list, so that two tools seldom stand before the same website at once.
All open-source tools and ours use the same model, gemini-3.5-flash-lite with the smallest thinking setting, and where they search, the same search service (Linkup). Every set-up comes from the tool's own docs and was tried on eight companies of an older test. Versions, set-up and code: tools/.

1. **Sumora company finder**, commit 5068807429903499a5309aec808103a26a640c82 of github.com/Sumora/people-api. Its industry is one of 45 fixed words.
2. **Crawl4AI 0.9.7**: crawl of six pages and its own extraction.
3. **ScrapeGraphAI 2.3.1**: its graph for several pages.
4. **fire-enrich** (commit 4ce8ba2f) on a self-hosted Firecrawl. It needs about four searches for a company, and our search allowance does not reach for all: it is asked about the first 35 companies of the drawn order, and compared only on those. It is not asked for the legal name. If its searches run out before the 35 are done, the rest counts as not asked.
5. **Crawl4AI Cloud**, company enrichment by website, bought through Treg. If the credit runs out, it is compared on the companies it was asked about.
6. **People Data Labs, Free Company Dataset** (CC BY 4.0), copy of July 2025: the newest one that can be had without an account. Its size and industry may be a year and a half old.
7. **Overture Maps, places** (December 2026).
8. **The model alone**: a yardstick, no rival. It shows what the model knows or guesses without reading anything.

Left out: services whose terms forbid such a test or such a use, tools that scrape LinkedIn, and services that need an account that we do not have (context.dev, Diffbot).

## The companies
60, by draw.py, out of a pool of 264,062 websites (pool.csv.gz, sha256 of the unpacked file `ff9072f985307920bd5c142868f301a349c7152f548f97c4aedf84e1d818064b`):
- 30 from OpenStreetMap: offices of companies, works and industrial sites with a website; six from each of five groups of countries (US and Canada; UK, Ireland, Australia, New Zealand; rest of Europe; Asia; everywhere else),
- 15 winners of EU public tenders of September to November 2026: five small, five middle, five large,
- 15 businesses of Wikidata with a website that are not closed; three from each group.
At most two companies of one country in a list (Wikidata: one), except in the first two groups.

**Why not out of one of the data sets we test?** Whoever is the pool finds every company in itself. So the pool comes from three lists that are not tested, and the two data sets that are tested are not the pool. The other way round, OpenStreetMap and Wikidata are not tested as tools. We cannot see whether a service has read them.
Every company of an earlier test of ours, of our building lists and of the two sister tests is left out (used.txt, as hashes). Order: sha256(seed | website). Nobody looks at a website beforehand. Dead, parked and unreadable websites stay in.

## Who is right
Readers (language models, Claude Opus) get a list of companies with values, mixed by a hash, equal values only once. No tool is named; they are not told that tools are compared. They find the facts themselves first, then judge each value: yes, no, cannot (BRIEF.md).
- Two readers for each value, each alone. Both yes = right, both no = wrong. Everything else goes to a third reader, who is not told why; two equal answers of three decide, otherwise "not settled".
- In the lists stand values that we know: controls.csv (six known companies, right and wrong values) and one value of another company at every second drawn company. A reader who says yes to more than 15% of the planted wrong ones or no to more than 15% of the known right ones is replaced, and that part is read again.
- Nobody looks at the answers before the readers are done. Our tool is not changed after the draw.

## What is published
For each company, fact and tool: right, wrong, not settled or nothing. No values, no rows of other services, no names of people. The website list from OpenStreetMap is under the ODbL (c) OpenStreetMap contributors.

## What this test cannot say
60 companies show big differences, not small ones. A small company often publishes neither size nor year: then no tool can be right, and the readers may not settle it. The judges are language models. Our online version may use another search service than this test.
