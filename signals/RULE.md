# What happened at this company lately? The rule
Written before any company was drawn. Frozen at: 2026-12-28 23:26:38 UTC. The companies are drawn with the randomness of drand round **6769171** (public, default network), which does not exist yet at that moment.
Nothing below is changed after that. Whatever has to deviate goes into DEVIATIONS.md with its time. The result is reported whatever it is.

**The question:** given only a company's website, what happened there in the last 30 days, on which day, and which page proves it?

**Who runs the test:** Sumora, which makes one of the tools. That is a conflict of interest; so the rule, the draw, the adapters, the readers' brief, every vote and the count can be checked.

## 1. The days
The last 30 days, both ends included; the last one is the day (UTC) on which the tools are asked. Seven days would be closer to how such a tool is used, but most companies have no news in a week, and the test would then mostly measure silence.

## 2. The companies
36. draw.py puts 60 out of pool.csv into a random order and takes the first 36, because the web searches we can pay for reach for no more than that (9 searches a company at most, all tools together); the number was fixed before the draw. The 60 come from three public lists: 30 **known** ones (Wikidata: companies with a website and at least 10 employees; four parts of the world, small, middle, large), 15 **young** ones (small and middle-sized firms in EU research projects, CORDIS) and 15 **ordinary** ones (winners of EU public tenders). At most 4 of one country in a list, 8 for the United States. Every company of an earlier test of ours, or that we used for building, was taken out of the pool before. Order: sha256(seed | website). Nobody looks at a website first. Dead and unreadable ones stay in. The order of the 60 is random too, so the first 36 are a fair draw, but the shares of the three lists in them are only about 2 : 1 : 1. Where a tool's credit ends early, it is compared on the first companies only, and the table says so.
This is a harder and more ordinary mix than the famous names such tests like. It says nothing about startups in the news every week.

## 3. What an event is
An event is something that happened at this very company (its units and brands included), or that was officially announced by it or about it, and that has a day: money raised, a purchase, sale or merger of a company, a new product, service or clear new feature, a named customer, order or contract won, a partnership, a person who joins or leaves a leading job, a new office, shop, plant, country or market, a big investment, hiring on a scale, an award, certificate or licence, published results, layoffs, a lawsuit, a fine, a breach, an outage, a recall, insolvency, a trade fair or an event of its own that it takes part in.

No event: advice, opinion, guides, portraits, market research, a review of the year, greetings, sales offers, movements of a share price, routine notices to a stock exchange, small fixes and changes that a customer would hardly notice, an article that only mentions the company, a rumour or plan that nobody has confirmed, news about another company of the same name, and old news told again.
The same event is the same deal, product, person, place, order or incident, whatever the words, the language, the day or the details. Two products are two events. Later news of one incident belongs to it.
**Open jobs are counted apart.** Our tool reads job boards and says how many jobs are open; the others do not. So the main table leaves out every claim of the kind "hiring", from any tool, and a second line gives the numbers with them.

## 4. The tools
Everyone gets the website, the days, and nothing else, once, on the same computer, in the same hour (GDELT's files are read right after, for the same days). Again, at most twice, only after a technical error (a search or a model call that failed on our line is one, also when the tool does not say so); an empty answer is an answer. From each answer the first 10 events count (our tool: and one line about open jobs). Versions, set-ups and the exact calls are in tools/; every set-up was tried on five pilot companies that are not in the pool.
1. **Sumora Free API**, open source, at commit 5068807429903499a5309aec808103a26a640c82: its own website, feeds, job boards, Hacker News, at most two web searches.
2. **Context.dev**, news search by website, 20 newest articles. A service; its terms allow tests and their publication.
3. **GDELT**, open data: all articles of the days in its Article List, by the company's name.
4. **GPT Researcher** 0.18.1, open source: a research agent, its defaults, up to four web searches.
5. **smolagents** 1.26.2, open source: an agent with web search (at most two) and a page reader.
6. **Plain search**: one web search and the picker. What anybody could write in an afternoon.

Not in the test, although we would have liked them: **PredictLeads** (needs an account; its sign-up has a check that a person fills it in, and we do not go past such a check with a program; its adapter is in tools/, never run) and **Akta** (needs its written permission to show results; we have none).

**The same money.** Tools 1 and 4 to 6 search with Linkup, only pages of these days, and all use gemini-3.5-flash-lite with as little thinking as it allows, the model our tool was built with. Other models may serve the other tools better or worse. GPT Researcher may search twice as often as we do because that is its default.
**The same picker.** Tools 2, 3 and 6 give articles, not events. One small question to the same model picks the events out of their articles (tools/common.py, PICK), the same for all three; it knows the definition above. Agents get the same question, word for word, and their report is brought into the common form by the same model, which adds and corrects nothing.
So the numbers of 2 and 3 are those of "their articles and a small model", not of the service alone.

## 5. The search by hand
Two readers who see no answer of any tool look up all companies themselves (HAND.md), with another search engine. What they find goes into the questions like the answers of one more tool. It widens the list of true events and is a yardstick that no tool had a hand in.

## 6. Who is right
Language models (Claude Opus) read all claims by BRIEF.md: the claims of all tools, the search by hand, about 20 planted wrong ones and about 12 known right ones, in one shuffled list, grouped by company. No tool is named and they are not told that tools are compared.
The planted wrong ones are real news changed in one point: another company of a similar name, an old event with a new day, another number, partner or place, a competitor's news. The known right ones are the company's own dated announcements. Both are made after the answers are in and before any reader starts, from pages, not from the answers. They count for no tool.
- A claim is **right** if a reader says yes to all five: this company; it happened, with the right names and numbers; it is an event; it became public inside the days (one day either way); its day is right (three days either way). One no makes it **wrong**. Otherwise the reader could not settle it.
- Two readers for each claim, each alone. If both say right or both say wrong, that is it. Everything else goes to a third reader, mixed with some settled ones; then two equal ones of three decide, else **unsettled**.
- Whether two claims tell the same event: both of the first two readers say so, or one and the third.
- Whether the page a tool names really says it is counted next to it, not as a condition, because many pages do not open for a program.
- A reader who calls more than two planted ones right, or more than three known right ones wrong, is replaced and that part is read again.
- Nobody of us looks at a verdict before all readers are done.

## 7. What is counted (score.py)
- **Found** (coverage): the share of all true events that this tool has. All true events = every different event that any tool or the search by hand gave and that was judged right. That is a relative measure: what nobody found is missing in it. Next to it, the mean over the companies that have a true event, so that one firm with a long list of product changes does not decide, and the share of those events that the search by hand found, to which no tool contributed.
- **Right** (precision): the share of its different events that is right. Wrong, unsettled and repeated ones are reported, with the reason why they are wrong.
- **For each company**: the number of companies at which the tool named at least one right event, next to the number of companies at which anybody found one. There a firm with twenty events counts as much as one with a single event. The paired test on companies belongs to this line.
- Nothing: companies for which it named no event. False alarm: a wrong event where nobody found a true one.
- Seconds (middle and nine of ten) and cost for a company. For Context.dev the time is the clock of the reseller plus our picker. GDELT has no honest time for one company: its files are read once for all.
- Ranges: for "found", companies drawn again 4,000 times; for "right", Wilson, 95%.
- Pairs: over companies, exact McNemar test on "at least one right event", and a test with random signs on the number of right events.
- **The hardest case:** every unsettled event of the rival counts as right and none of ours. We say that we find more than another tool only if the number of right events is higher with p < 0.05 also in the hardest case, and we say "better" only if our share of right ones is not lower as well.

## 8. What is published
The companies, all votes without the texts, and the counts. No names of people, no rows of any service, no texts of events. Our search supplier in this test is Linkup; the server behind freeapi.trysumora.com may use another one.
GDELT Project: https://www.gdeltproject.org/. Company lists: CORDIS (European Union, CC BY 4.0), Wikidata (CC0), Tenders Electronic Daily.

## 9. What this test cannot say
36 companies are few: only big differences can be shown. The readers are models, both of the same make, so they can share a mistake; and they judge by the public web of these days, like the tools do. Articles behind a wall count as unsettled where nothing else is public. The definition of an event is ours; it was written before the draw, and the tools that need it were told it. Every tool could be set up in another way; tell us a better one and we ask it on a new draw.
Others have measured this before: akta.pro, a news service, compared ten sources on 133 companies (github.com/akta-pro/benchmark-company-news-retrieval), with one model as the judge and mostly bigger companies. We took over the idea of counting against the events that anybody found; we add blind double reading, planted errors, a draw that nobody could steer, and open-source tools.

## Deviations
