# Who runs this company? A blind test

**[See it as a page](https://trysumora.com/people-api)** · 28 and 29 December 2026. Given **only a company's website address**, name the person who runs it today.

[![79 tiles, one per company: the test build right on 52](board.png)](https://trysumora.com/people-api)

Each tile is one company, easiest first; the picture shows our test build of 28 December. On [the page](https://trysumora.com/people-api) you can turn the board to the other tools.

![Right names out of 79 companies](chart.svg)

| 79 companies | right | wrong | not settled | named nobody | of its names, right |
|---|---|---|---|---|---|
| **Sumora Free API**, online and [open source](https://github.com/Sumora/people-api) (three hours later) | **49 (62%)** | 12 | 3 | 15 | 77% |
| Sumora, test build of the product, not live (28 December) | 52 (66%) | 12 | 7 | 8 | 73% |
| **Treg**, people search | 24 (30%) | 12 | 5 | 38 | 59% |
| **Monid**, people search | 17 (22%) | 14 | 2 | 46 | 52% |
| **whorunsit** 0.1.0, our free [open-source tool](https://github.com/Sumora/whorunsit) | 15 (19%) | 1 | 0 | 63 | 94% |

**We made this test and we sell one of these tools.** So don't take our word for it. Every vote is in this folder, and two commands repeat the draw and the count:

```
python3 draw.py     # draws the same 79 companies again from the pool of 10,779
python3 score.py    # counts everything again from the readers' votes
```

## The version you can use: Sumora Free API
On 28 December we tested a build that nobody outside could try. That is not good enough for a public test, so a few hours later (29 December in India) we asked the version that went online that night, once, about the same 79 companies. In the files it is called **Online**. It searched the web with Linkup. Since then the search behind our server has changed and some rules got stricter, so the answers of today can differ.

- **Right on 49, Treg on 24, Monid on 17.** It alone was right on 29 companies against Treg (Treg alone: 4) and on 35 against Monid (Monid alone: 3).
- With every unsettled name of theirs counted as right and none of ours: 29 to 9 against Treg (p = 0.002), 35 to 5 against Monid.
- If every single name Treg gave had been right, Treg would have 41. Then our lead would not be certain any more (p = 0.26).
- **Its "sure" was right 32 times out of 36,** its "likely" 17 out of 28.
- **It is slower than Treg:** half of the answers came within 10.9 seconds, nine of ten within 32.
- **What we could not make equal:** it ran about three hours after the others. Its code had been fixed before, on other companies, but we knew the results of 28 December by then. Its new names went to new readers by the same rule, mixed with planted wrong ones and known right ones (rounds 3 and 4 in `votes.csv`). An earlier version of it was run in round 3; it searched too much and was dropped because of its cost, before round 4.
- You can repeat it: the code is in [people-api](https://github.com/Sumora/people-api), and `finder/compare.py` runs it over `companies.csv`.

The rest of this page is about the first test, of 28 December.

## What we found
1. **Sumora named the right person about twice as often as the next tool.** It alone was right on 29 companies against Treg (Treg alone: 1) and on 36 against Monid (Monid alone: 1).
2. **It holds when doubt goes against us.** Count every unsettled name of theirs as right and every unsettled one of ours as not right: 29 to 6 against Treg (p = 0.0001), 36 to 3 against Monid.
3. **Even if every single name they gave had been right**, Treg would have 41 and Monid 33, still fewer than our 52. In that extreme case the lead over Treg is no longer statistically certain (p = 0.09).
4. **Finding somebody at all is the hard part for the people searches.** Treg named nobody on 38 companies and Monid on 46.
5. **Nobody was right on 26 of the 79.** This is not a solved problem, for us either.

## Where we are not better
- **We gave 12 wrong names, as many as Treg.** We named more people, so our share of right names is higher, but only about three in four are confirmed right.
- **Our "sure" is not always right:** 33 of 36 were. Of the 35 we called "likely", 19 were right.
- **We are not faster than Treg.** Half of the answers came within 4.1 seconds from both. Monid took 13.9 by its own clock, whorunsit 10.
- **If a wrong name costs you more than no name, use whorunsit.** It names few people, and 15 of its 16 names were right.

## What this test cannot tell you
- **79 companies are few.** With 95% certainty the true share lies between 55 and 75% for Sumora, 21 and 41% for Treg, 14 and 32% for Monid. Whether Treg beats whorunsit, or Monid does, is not proven here.
- **The readers were AI models** (Claude Opus), not people. They judge by what the public web says. Somebody who really runs a company but appears nowhere on the web would be judged unfairly, and that would hurt a contact database more than a tool that reads the web, like ours. That is why finding 3 is there.
- **Treg and Monid also resell web search and much more.** Somebody could build a finder like ours out of them. We tested the people search they offer for this question. Our set-up of them may not be the best possible; it is in `rivals/`.
- One of Treg's sources, LeadMagic, was left out because its terms do not allow benchmarks. By Treg's own numbers it finds somebody in 4 of 100 such calls.
- No e-mail addresses and no telephone numbers were tested, and no big contact databases.
- **We do not rank prices.** The Free API takes half a cent for each person it names and nothing for nobody (price of 29 December); in the test it cost us 1.33 cents a company. Of the test of 28 December: we were charged 0.25 cents a company at Treg and 0.43 at Monid. Ours is not a price but our own cost: 0.21 cents as long as our searches are free, 1.32 cents when they are not.

## How it was done
1. **First the rule, then the companies.** The tools, settings, judging and counting were frozen at 15:53 UTC, and the list of their hashes got a public time stamp (OpenTimestamps).
2. **A draw nobody could steer.** The seed is [drand round 6768088](https://api.drand.sh/public/6768088), a public random number that did not exist until 16:01 UTC. 55 companies come from [People Data Labs' free company dataset](https://docs.peopledatalabs.com/docs/free-company-dataset) and 24 are winners of EU public tenders. Companies we had used before were taken out. Nobody looked at a website first, and dead ones stayed in.
3. **The same question for all:** the website address, nothing else, asked once from the same computer. The same code picks one person out of Treg's and Monid's rows.
4. **Blind judging.** Two readers looked up each name, each alone. They were not told that tools were compared. Where they differed, a third decided.
5. **The readers were tested too.** We mixed in 21 wrong names: none was called right. We mixed in 15 names known to be right: all were called right. The first two readers agreed at once on 121 of 138.

## What went wrong
Everything is in [DEVIATIONS.md](DEVIATIONS.md). The two that matter:
- **Our script first treated Monid unfairly.** It asked too often, hit Monid's request limit and counted the failed questions as "nobody". We threw those answers away and asked again. In the final count Monid has no failed question.
- **Monid was finished with a second API key**, because our own account was let through only about once every eight minutes. Its names were therefore judged in a second round, by the same rule.

## What we keep back, and why
- **Names of people, and the answers of the other services.** We publish only right, wrong, not settled or nobody. The readers' votes show the websites they relied on, not the pages.
- **Who supplies our web search.** This is a test of whole finders, not of their suppliers. The supplier of the test build does not allow publishing tests of its service, so we do not name it. One file name in the frozen list would give it away, so the list and its time stamp are not in this folder.

## The files
| | |
|---|---|
| `RULE.md` | the rule, word for word as frozen before the draw |
| `DEVIATIONS.md` | everything that did not go by it, with times |
| `BRIEF.md` | what the readers were told |
| `companies.csv`, `pool.csv`, `draw.py` | the 79 companies, the pool, the draw |
| `answers.csv` | per company and tool: named somebody or not, seconds, cost |
| `votes.csv` | every reader's vote on every name, planted ones included |
| `score.py` | the count |
| `rivals/` | how we asked the other three tools |

## Think a verdict is wrong?
Open an issue with the website and a public source. If you are right, we correct it here and keep the old number visible. **Treg and Monid: if you would have set up your search differently, tell us how and we will run it on a new draw.**

Company data: People Data Labs, CC BY 4.0, and the EU's Tenders Electronic Daily. Code: MIT.
