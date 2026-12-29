#!/usr/bin/env python3
"""One question, many tools, blind readers. Standard library only.

    python3 bench.py tools                                                         which tools there are, and what each one needs
    python3 bench.py run   --tool whorunsit --question people --companies people/companies.csv --out my
    python3 bench.py judge --question people --companies people/companies.csv --out my             makes the blind lists
    python3 bench.py judge --question people --companies people/companies.csv --out my --read      and has them read (BENCH_READER)
    python3 bench.py score --question people --companies people/companies.csv --out my             counts your own run
    python3 bench.py score --question people                                       counts the published test again

`run` asks a tool (or several: --tool a,b,c, in turn) about each website, one try, again only after a technical error, and writes my/raw/<tool>.jsonl.
`judge` puts all answers into one shuffled list with planted wrong ones and known right ones. No reader sees which tool said what.
Everything with names in it stays in my/raw and my/judging: do not publish those two folders."""
import argparse, csv, hashlib, json, math, os, queue, random, re, shlex, subprocess, sys, threading, time
from collections import Counter
from pathlib import Path
from unicodedata import combining, normalize

HERE = Path(__file__).resolve().parent
QUESTIONS = ("people", "company", "signals")
WORDS = {"right": "r", "wrong": "w", "unsettled": "u", "nothing": "n"}


def table(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def lines(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()] if Path(path).exists() else []


def tool_card(tool):
    path = HERE / "tools" / tool / "tool.json"
    if not path.exists():
        sys.exit(f"no tool {tool!r}: there is no {path}")
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- run

class Tool:
    """The running program of one tool. It is asked over its standard input and answers with one line of JSON (tools/adapter.py)."""

    def __init__(self, command, log):
        self.log, self.said = open(log, "a", encoding="utf-8"), queue.Queue()
        self.program = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, encoding="utf-8", bufsize=1)
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        for line in self.program.stdout:
            self.said.put(line)
        self.said.put(None)

    def hear(self, seconds):
        try:
            line = self.said.get(timeout=seconds)
        except queue.Empty:
            return {"error": f"no answer in {seconds:.0f} seconds"}
        if line is None:
            return {"error": "the tool stopped, see its log"}
        try:
            return json.loads(line)
        except ValueError:
            return {"error": "not JSON: " + line[:200]}

    def ask(self, question, website, seconds):
        try:
            self.program.stdin.write(json.dumps({"question": question, "website": website}) + "\n")
            self.program.stdin.flush()
        except OSError:
            return {"error": "the tool stopped, see its log"}
        return self.hear(seconds)

    def stop(self):
        """Its input ends, so it ends by itself; a tool that hangs is stopped."""
        try:
            self.program.stdin.close()
            self.program.wait(5)
        except (OSError, subprocess.TimeoutExpired):
            self.program.kill()
            self.program.wait()
        self.log.close()


class Asked:
    """One tool, its command and its file of answers."""

    def __init__(self, name, o):
        card = tool_card(name)
        if o.question not in card["questions"]:
            sys.exit(f"{name} answers {', '.join(card['questions'])}, not {o.question}")
        self.name, self.raw, self.running, self.stopped, self.question, self.seconds = name, Path(o.out) / "raw", None, False, o.question, o.seconds
        self.raw.mkdir(parents=True, exist_ok=True)
        python = shlex.split(o.python.replace("{tool}", name)) if o.python else [sys.executable]
        self.command, self.file = [*python, f"{o.folder or HERE}/tools/{name}/ask.py"], self.raw / f"{name}.jsonl"
        self.done = {one["website"] for one in lines(self.file)}

    def start(self):
        if not self.running:
            self.running = Tool(self.command, self.raw / f"{self.name}.log")
            hello = self.running.hear(300)
            if not hello.get("ready"):
                self.stop()
                sys.exit(f"{self.name} does not start: {hello.get('error', hello)}  ({self.raw / (self.name + '.log')})")

    def stop(self):
        if self.running:
            self.running.stop()
            self.running = None

    def ask(self, website):
        for turn, wait in enumerate((0, 5, 20), 1):                 # two more tries, only after a technical error, the same for all
            time.sleep(wait)
            self.start()
            at, began = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), time.time()
            said = self.running.ask(self.question, website, self.seconds)
            ended = time.time()
            if said.get("stop"):
                print(f"{website:40} {self.name:22} stops here: {said['stop']}", flush=True)
                self.stopped = True
                return
            if not said.get("error"):
                break
            self.stop()                                             # it may still be busy with this one: a new start for the next
        row = dict(website=website, tool=self.name, seconds=round(ended - began, 2), tries=turn, failed=bool(said.get("error")), at=at, began=round(began, 2), ended=round(ended, 2), answer=said)
        with open(self.file, "a", encoding="utf-8") as file:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
        found = "ERROR " + said["error"][:80] if row["failed"] else f"{len(claims(self.question, said))} answered"
        print(f"{website:40} {self.name:22} {found}  {row['seconds']} s", flush=True)


def run(o):
    """Company by company: all tools are asked about one before the next one comes, and each time another tool goes first."""
    some = [Asked(name, o) for name in o.tool.split(",")]
    for number, company in enumerate(table(o.companies)[: o.first or None]):
        if o.while_true and subprocess.run(o.while_true, shell=True).returncode:
            print(f"{number} companies asked, then the command after --while said stop")
            break
        turn = number % len(some)
        for tool in some[turn:] + some[:turn]:
            if company["website"] not in tool.done and not tool.stopped:
                tool.ask(company["website"])
    for tool in some:
        tool.stop()


# ---------------------------------------------------------------- judge

def claims(question, answer):
    """What a reader looks up, one line each: a name; each fact; each event."""
    if question == "people":
        return [answer["name"]] if answer.get("name") else []
    if question == "company":
        return [f"{field}: {one['value'] if isinstance(one, dict) else one}" for field, one in (answer.get("facts") or {}).items() if one]
    return [" | ".join(str(one.get(key) or "") for key in ("date", "what", "source")) for one in answer.get("events") or []]


def fold(text):
    text = "".join(c for c in normalize("NFKD", text or "") if not combining(c)).lower()
    return text.translate(str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ß": "ss", "æ": "ae"}))


def same(question, a, b):
    """The same person written in two ways (order, accents, titles, a second first name, Bob A. Ray and Bob Ray)? Facts and events have to be written alike."""
    if " ".join(fold(a).split()) == " ".join(fold(b).split()):
        return True
    if question != "people":
        return False
    x, y = (re.findall(r"[^\W\d_]+", re.sub(r"\([^)]*\)|\b(dr|prof|ing|mag|mr|mrs|ms|mba|phd|dipl|msc|bsc)\b\.?", " ", fold(name))) for name in (a, b))
    if not x or not y:
        return False
    short, long = sorted((x, y), key=len)
    if set(x) == set(y) or len(short) > 1 and all(word in long for word in short):
        return True
    return len(short) > 1 and x[-1] == y[-1] and (x[0].startswith(y[0]) or y[0].startswith(x[0]))


def blind(question, companies, answers, seed, wrong, known):
    """-> the key: every different claim once, who made it, and among them planted wrong ones and known right ones. `answers`: {tool: {website: answer}}."""
    key = lambda *words: hashlib.sha256("|".join((seed, *words)).encode()).hexdigest()
    about, found = {one["website"]: one for one in companies}, []
    for tool, its in answers.items():
        for website, answer in its.items():
            for claim in claims(question, answer) if website in about else []:
                there = next((one for one in found if one["website"] == website and same(question, one["claim"], claim)), None)
                if there:
                    there["by"] += [tool] if tool not in there["by"] else []
                else:
                    found.append(dict(website=website, claim=claim, by=[tool], kind="answer"))
    given, sites = sorted(found, key=lambda one: key("from", one["website"], one["claim"])), sorted(about, key=lambda site: key("plant", site))
    lent = iter([one for one in given if one["website"] not in sites[:wrong]])
    for site, one in zip(sites[:wrong], lent):                      # a true person of another company of this test
        found.append(dict(website=site, claim=one["claim"], by=[], kind="planted"))
    for one in known:
        about.setdefault(one["website"], one)
        found.append(dict(website=one["website"], claim=one["claim"], by=[], kind="known right"))
    found.sort(key=lambda one: key(one["website"], one["claim"]))
    return [dict(q=number, company=about[one["website"]].get("company", ""), country=about[one["website"]].get("country", ""), size=about[one["website"]].get("size", ""), **one) for number, one in enumerate(found, 1)]


def settled(votes):
    """The verdict of two readers, and of a third one where they do not agree on yes or on no. None while the third is missing."""
    first = votes[:2]
    if len(first) == 2 and first[0] == first[1] != "cannot":
        return {"yes": "right", "no": "wrong"}[first[0]]
    if len(votes) < 3:
        return None
    return "right" if votes[:3].count("yes") >= 2 else "wrong" if votes[:3].count("no") >= 2 else "unsettled"



def judge(o):
    folder = Path(o.out) / "judging"
    folder.mkdir(parents=True, exist_ok=True)
    hidden, brief = folder / "KEY-do-not-open.json", HERE / o.question / "BRIEF.md"
    if not hidden.exists():
        answers = {path.stem: {one["website"]: one["answer"] for one in lines(path)} for path in sorted((Path(o.out) / "raw").glob("*.jsonl"))}
        if not answers:
            sys.exit(f"no answers in {o.out}/raw: run some tools first")
        seed = o.seed or str(random.SystemRandom().getrandbits(64))
        key = blind(o.question, table(o.companies), answers, seed, o.planted, table(o.known) if o.known else [])
        hidden.write_text(json.dumps(key, ensure_ascii=False, indent=0), encoding="utf-8")
        parts = max(1, math.ceil(len(key) / o.part))
        for number in range(parts):
            some = key[number * len(key) // parts:(number + 1) * len(key) // parts]
            write_questions(folder / f"questions-{number + 1}.jsonl", some, o.question)
        print(f"{len(key)} questions in {parts} parts for two readers each: {dict(Counter(one['kind'] for one in key))}")
        if not o.known:
            print("No known right ones among them. Give some with --known file.csv (website,company,country,size,claim): without them nobody sees whether a reader says no too easily.")
    key = json.loads(hidden.read_text(encoding="utf-8"))
    parts = sorted(folder.glob("questions-[0-9]*.jsonl"))
    if o.read:
        for path in parts:
            for reader in (1, 2):
                read(brief, path, folder / f"answers-{path.stem[10:]}-{reader}.jsonl")
    votes = collect(folder)
    open_ones = [one for one in key if len(votes.get(one["q"], [])) == 2 and settled(votes[one["q"]]) is None]
    if all(len(votes.get(one["q"], [])) >= 2 for one in key) and not (folder / "questions-third.jsonl").exists():
        write_questions(folder / "questions-third.jsonl", open_ones, o.question)
        print(f"{len(open_ones)} questions go to a third reader: {folder}/questions-third.jsonl")
    if o.read and open_ones:
        read(brief, folder / "questions-third.jsonl", folder / "answers-third.jsonl")
        votes = collect(folder)
    missing = [one["q"] for one in key if settled(votes.get(one["q"], [])) is None]
    if missing:
        print(f"{len(missing)} questions still wait for a reader. Give each reader {brief} and one file questions-*.jsonl, nothing else;")
        print(f"the answers go to {folder}/answers-<part>-1.jsonl, answers-<part>-2.jsonl and answers-third.jsonl. Then run this again.")
        return
    write_votes(o, key, votes)


def write_questions(path, some, question):
    show = lambda one: {**{word: one[word] for word in ("q", "company", "website", "country", "size")}, "name" if question == "people" else "claim": one["claim"]}
    path.write_text("".join(json.dumps(show(one), ensure_ascii=False) + "\n" for one in some), encoding="utf-8")


def read(brief, questions, answers):
    """BENCH_READER is any program that can look things up on the web, takes its task on standard input and answers there. For example:
    BENCH_READER='claude -p --model opus --allowedTools WebSearch,WebFetch'"""
    program = os.environ.get("BENCH_READER")
    if not program:
        sys.exit(read.__doc__)
    done, todo = {one["q"] for one in lines(answers)}, lines(questions)
    todo = [one for one in todo if one["q"] not in done]
    for at in range(0, len(todo), 10):                              # ten at a time: a new reader who remembers nothing
        some = todo[at:at + 10]
        task = brief.read_text(encoding="utf-8") + "\n\nDo not write a file: print the JSON lines, nothing else. The questions:\n" + "\n".join(json.dumps(one, ensure_ascii=False) for one in some)
        said = subprocess.run(shlex.split(program), input=task, capture_output=True, text=True, encoding="utf-8", timeout=3600).stdout
        asked = {one["q"] for one in some}
        with open(answers, "a", encoding="utf-8") as file:
            for line in said.splitlines():
                try:
                    one = json.loads(line.strip().strip("`"))
                except ValueError:
                    continue
                if isinstance(one, dict) and one.get("q") in asked and one.get("answer") in ("yes", "no", "cannot"):
                    asked.discard(one["q"])
                    file.write(json.dumps(one, ensure_ascii=False) + "\n")
        print(f"{answers.name}: {len(some) - len(asked)} of {len(some)} read", flush=True)


def collect(folder):
    """{question: [vote, vote, third vote]} in the order first reader, second reader, third reader."""
    votes = {}
    for reader in ("*-1", "*-2", "third"):
        for path in sorted(folder.glob(f"answers-{reader}.jsonl")):
            for one in lines(path):
                votes.setdefault(one["q"], []).append(one["answer"])
    return votes


def write_votes(o, key, votes):
    """votes.csv and answers.csv: no names in them, these two can be published."""
    with open(Path(o.out) / "votes.csv", "w", newline="", encoding="utf-8") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["question", "website", "kind", "said_by", "reader1", "reader2", "reader3"])
        for one in key:
            its = votes[one["q"]]
            out.writerow([one["q"], one["website"], one["kind"], " ".join(one["by"]), *its[:2], its[2] if len(its) > 2 else ""])
    with open(Path(o.out) / "answers.csv", "w", newline="", encoding="utf-8") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["website", "tool", "answered", "sure", "seconds", "usd", "searches", "failed"])
        for path in sorted((Path(o.out) / "raw").glob("*.jsonl")):
            for one in lines(path):
                said = one["answer"]
                out.writerow([one["website"], path.stem, len(claims(o.question, said)), said.get("sure", ""), one["seconds"], said.get("usd", ""), said.get("searches", ""), "yes" if one["failed"] else "no"])
    print(f"votes.csv and answers.csv are in {o.out}. Now: python3 bench.py score --question {o.question} --companies {o.companies} --out {o.out}")


# ---------------------------------------------------------------- score

def wilson(x, n, z=1.96):
    """95% range of a share, in percent."""
    if not n:
        return [0, 0]
    p, d = x / n, 1 + z * z / n
    middle, half = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return [round(100 * (middle - half)), round(100 * (middle + half))]


def mcnemar(only_a, only_b):
    """Exact, two-sided."""
    n = only_a + only_b
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2 ** n) if n else 1.0


def count_people(sites, answers, votes, tools, ours=()):
    """-> the counted part of result.json for a question where a tool gives one answer a company."""
    verdict, readers = {tool: {} for tool in tools}, dict(planted_wrong=0, caught=0, known_right=0, confirmed=0, agree=0, of=0)
    for one in votes:
        its = [one[f"reader{n}"] for n in (1, 2, 3) if one[f"reader{n}"]]
        said = settled(its) or "unsettled"
        readers["of"] += 1
        readers["agree"] += its[0] == its[1] != "cannot"
        if one["kind"] == "planted":
            readers["planted_wrong"] += 1
            readers["caught"] += said == "wrong"
        elif one["kind"] == "known right":
            readers["known_right"] += 1
            readers["confirmed"] += said == "right"
        for tool in one["said_by"].split():
            if tool in verdict:
                verdict[tool][one["website"]] = said
    rows, by = [], {}
    for tool in tools:
        its = {one["website"]: one for one in answers if one["tool"] == tool}
        asked = [site for site in sites if site in its]
        by[tool] = {site: verdict[tool].get(site, "nothing") for site in asked}
        assert {site for site in asked if int(its[site]["answered"])} == {site for site in asked if by[tool][site] != "nothing"}, f"{tool}: answers and votes do not fit"
        count, seconds, n = Counter(by[tool].values()), sorted(float(its[site]["seconds"]) for site in asked), len(asked)
        spent = [float(its[site]["usd"]) for site in asked if its[site]["usd"] != ""]
        named = n - count["nothing"]
        rows.append(dict(id=tool, asked=n, **{word: count[word] for word in WORDS}, right_range=wilson(count["right"], n), named_right_range=wilson(count["right"], named), failed=sum(its[site]["failed"] == "yes" for site in asked),
                         median_s=round(seconds[n // 2], 1), p90_s=round(seconds[int(n * .9)], 1), usd_per_company=round(sum(spent) / n, 5) if spent else None,
                         searches_per_company=round(sum(float(its[site]["searches"] or 0) for site in asked) / n, 1) if any(its[site]["searches"] for site in asked) else None,
                         by_company="".join(WORDS[by[tool][site]] if site in its else "-" for site in sites)))
    pairs = []
    for at, a in enumerate(tools):
        for b in tools[at + 1:]:
            both = [site for site in sites if site in by[a] and site in by[b]]
            right = lambda tool, *kinds: {site for site in both if by[tool][site] in kinds}
            x, y = right(a, "right"), right(b, "right")
            hard = None
            if a in ours and b not in ours:                         # every unsettled answer of theirs counts as right, none of ours
                z = right(b, "right", "unsettled")
                hard = [len(x - z), len(z - x)]
            pairs.append(dict(a=a, b=b, companies=len(both), only_a=len(x - y), only_b=len(y - x), p=mcnemar(len(x - y), len(y - x)), hardest=hard, hardest_p=mcnemar(*hard) if hard else None))
    nobody = sum(all(by[tool].get(site) != "right" for tool in tools) for site in sites)
    return dict(tools=rows, pairs=pairs, readers=readers, nobody_right_on=nobody)


def show(result):
    print(f"{result['companies']} companies\n")
    print(f"{'':26}{'asked':>6}{'right':>7}{'range':>10}{'wrong':>7}{'unsettled':>11}{'nothing':>9}{'half in':>9}{'9 of 10 in':>12}{'cents':>8}")
    for one in result["tools"]:
        cents = "" if one["usd_per_company"] is None else f"{100 * one['usd_per_company']:.2f}"
        print(f"{one['id']:26}{one['asked']:>6}{one['right']:>7}{'{}-{}%'.format(*one['right_range']):>10}{one['wrong']:>7}{one['unsettled']:>11}{one['nothing']:>9}{one['median_s']:>8}s{one['p90_s']:>11}s{cents:>8}")
    print("\nPairs: only the first right, only the second right, exact McNemar test")
    for one in result["pairs"]:
        print(f"  {one['a']} and {one['b']}: {one['only_a']} to {one['only_b']}, p = {one['p']:.2g}" + (f"; hardest case {one['hardest'][0]} to {one['hardest'][1]}, p = {one['hardest_p']:.2g}" if one["hardest"] else ""))
    print("\nReaders:", result["readers"], "| nobody was right on", result["nobody_right_on"], "companies")


def score(o):
    if not o.out:                                                   # the published test of this question counts itself
        script = HERE / o.question / "score.py"
        if not script.exists():
            sys.exit(f"there is no {script}")
        sys.exit(subprocess.run([sys.executable, str(script)], cwd=script.parent).returncode)
    if o.question != "people":
        sys.exit("Your own run is counted here for people only: one answer a company. For the other two see score.py in their folders.")
    answers, sites = table(Path(o.out) / "answers.csv"), [one["website"] for one in table(o.companies)]
    result = dict(question=o.question, companies=len(sites), **count_people(sites, answers, table(Path(o.out) / "votes.csv"), sorted({one["tool"] for one in answers})))
    (Path(o.out) / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    show(result)


def tools(o):
    for path in sorted((HERE / "tools").glob("*/tool.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        print(f"{path.parent.name:22} {card['version']:26} {card['licence']:12} {', '.join(card['questions'])}\n{'':22} needs: {', '.join(card['needs']) or 'nothing'}\n{'':22} install: {card['install']}")


def main():
    said = argparse.ArgumentParser("bench.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    said.add_argument("what", choices=["tools", "run", "judge", "score"])
    said.add_argument("--question", choices=QUESTIONS, default="people")
    said.add_argument("--companies", help="a CSV file with at least the column website; company, country and size help the readers")
    said.add_argument("--out", help="your folder")
    said.add_argument("--tool", help="one, or several with commas between them")
    said.add_argument("--python", help="how to start Python for this tool, if not with this one: 'venv/bin/python', 'docker exec -i {tool} python'")
    said.add_argument("--folder", help="where this repository is for that Python, if somewhere else")
    said.add_argument("--first", type=int, help="only the first so many companies")
    said.add_argument("--while", dest="while_true", metavar="COMMAND", help="run this before each company and stop when it fails, for example when your searches are used up")
    said.add_argument("--seconds", type=float, default=600, help="how long one answer may take")
    said.add_argument("--seed", help="for the shuffle; else a random one")
    said.add_argument("--planted", type=int, default=15, help="how many wrong answers are planted")
    said.add_argument("--known", help="a CSV file of known right answers: website,company,country,size,claim")
    said.add_argument("--part", type=int, default=40, help="most questions for one reader")
    said.add_argument("--read", action="store_true", help="have the lists read by BENCH_READER")
    o = said.parse_args()
    for need in {"run": ("tool", "companies", "out"), "judge": ("companies", "out"), "score": ("companies",) if o.out else ()}.get(o.what, ()):
        if not getattr(o, need):
            said.error(f"{o.what} needs --{need}")
    {"tools": tools, "run": run, "judge": judge, "score": score}[o.what](o)


if __name__ == "__main__":
    main()
