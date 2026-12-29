# Taking part

## Add your tool
You need one small program that takes a website and gives an answer with its source.

1. Copy `tools/example/` to `tools/your-tool/`.
2. In `ask.py` write `ask(question, website)`. Return what your tool says, nothing more:
   - people: `{"name": "Ada Byron", "job": "CEO", "source": "https://acme.com/about"}`, or `{}` for nobody
   - company: `{"facts": {"town": {"value": "Paris", "source": "https://..."}}}`
   - signals: `{"events": [{"what": "...", "date": "2026-12-20", "source": "https://..."}]}`

   Raise an error when the tool breaks: that is not the same as finding nobody. Add `usd` if you know what the answer cost.
   Not Python? Any program works that reads one JSON question a line and writes one JSON answer a line; `tools/adapter.py` shows the form.
3. In `tool.json` write the exact version, the licence, the install line and what it needs. Keys come from environment variables. Never put a key in a file.
4. Try it: `python3 bench.py run --tool your-tool --question people --companies people/companies.csv --out my --first 3`
5. Open a pull request.

**What we take:** any tool that a stranger can run, or any service whose terms do not forbid a public test. Please link the sentence in the terms. Tuning on the companies of a published test is easy and makes the numbers worthless, so **a new tool gets its numbers in the next test, on companies nobody knows yet**, together with all others.

**If it is your own tool or service:** tell us the set-up you think is best. We will use it as long as every customer can use it too.

## You think a verdict is wrong
Open an issue with the website and one public source that says who really runs the company (or what the fact, or the event, really is). Please write no private data. If you are right, we correct the file, count again, and keep the old number visible beside the new one.
You can see every vote in `votes.csv`. The names themselves are not in this repository; in an issue we tell you for one company which verdict belongs to your name.

## You found a mistake in the rule, the draw or the count
That is worth more than any tool. Open an issue. `python3 -m unittest discover tests` checks the draw and the count of every published test.

## Judge for yourself
`bench.py judge` makes a blind list out of any run, with planted wrong answers in it. You can have it read by people or by any AI model that can search the web. If your readers come to other verdicts than ours, we want to know.
