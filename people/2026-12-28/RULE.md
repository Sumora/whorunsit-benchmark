# Who runs this company? The rule, written before any company was drawn
Written 2026-12-28 15:53:13 UTC. The companies are drawn with the randomness of drand round **6768088** (public, default network), which does not exist yet.
Nothing below is changed after that. Whatever has to deviate is written under "Deviations" with its time. The result is reported whatever it is.

**The question:** given only a company's website address, name the person who runs it today.

**Who runs the test:** Sumora, which sells one of the tools. That is a conflict of interest; so the rule, the draw, the code of the count, the readers' brief and the verdicts can be checked.

## The tools
Everyone gets the website address and nothing else. Each may name one person. Each is asked once, from the same computer (a Mac in India), one company after the other.
1. **Sumora**: the finder we are building into the product (code/k5.py, not live yet). Reads the front page and web search results, a small language model picks. It says "sure", "likely" or nobody; sure and likely both count as an answer. Tuned on 291 older companies, none of them here.
2. **Treg**: `treg.people.search:flash`, website + title list, 5 rows, strict filters, at most 6 cents a call; nobody -> a second call with a second title list.
3. **Monid**: has no single people finder, so the user chains: fuseai people search, then anyapi quickenrich, then fuseai with the second title list.
4. **whorunsit 0.1.0**: our free open-source tool, from PyPI, unchanged.
Set-up of 2 and 3 was chosen on 27 December on five companies of a pilot, before any test, and is unchanged since. The same code picks one name out of their rows (rivals/pick.py).
**Left out of Treg's route:** LeadMagic, one of its sources, because its terms forbid benchmarks. Treg's own count says it finds somebody in 4 of 100 such calls.
**What this does not test:** both services also resell web search and many other things; somebody could build a finder like ours out of them. We test the people search they offer for this question. No e-mail addresses, no telephone numbers, no other tools.
Again only after a technical error (two more tries, the same for all). An empty answer is an answer.
**Money:** what is left of our Treg and Monid credit. If one runs out, only companies that all tools were asked about are compared, in the drawn order.

## The companies
80 (fewer if a group has no unused companies left), by draw80.py: 55 from People Data Labs' free company dataset (five groups of countries, each 6 small, 3 middle, 2 large) and 25 winners of EU public tenders (13, 7, 5).
Every company that was in any earlier test, or was looked at, is left out. Order: sha256(seed | website). Nobody looks at a website beforehand. Dead and unreadable ones stay in.

## Who is right
Readers (language models, Claude Opus) get company, website, country, size and one name, in one shuffled list, with 15 planted wrong names and 10 known right ones. No tool is named, and they do not know how many tools there are. They look it up themselves in public sources by judging/BRIEF.md.
- Two readers per name, each alone. Both yes = right. Both no = wrong. Anything else goes to a third reader, who is not told why; then two equal answers of three decide, otherwise "undecided".
- A reader who says yes to 2 or more planted names, or no to 3 or more known right ones, is replaced and that part is read again.
- Nobody looks at a name before the readers are done.

## What is counted (score.py)
Main number: **right names out of all companies.** Next to it: wrong, undecided, nobody, share of the given names that is right, seconds. 95% ranges by Wilson. Pairs by McNemar's exact test, two-sided.
**Hardest case:** every undecided name of a rival counted as right and every undecided one of ours as not right. We say "better" only if we also win that one with p < 0.05.
Cost is reported apart, because the numbers are not the same thing: for Treg and Monid what a customer is charged, for us what a search costs us, both with our free search allowance and without it (0.4 cents a search).

## What is published
Counts, the list of companies, and right / wrong / nobody per tool and company. No names of people, and no rows of Treg, Monid or their sources. Our search supplier's terms do not allow publishing tests of its service; this is a test of our finder as a whole, and we say that we do not name the supplier for that reason.

## Deviations
