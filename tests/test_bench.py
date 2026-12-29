"""python3 -m unittest discover tests      no network, no keys, nothing to install"""
import gzip
import contextlib, io, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import adapter, bench, door                                          # noqa: E402

COMPANIES = "website,company,country,size\n" + "".join(f"w{n}.com,Firm {n},FR,11-50\n" for n in range(6))
SIGNALS_SEED = "3f5ff60568fe76a383108168cdb0827b859e01602793445555fd5882ba78faad"      # https://api.drand.sh/public/6769171
FAKE = '''import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); from adapter import serve
def ask(question, website):
    print("noise on standard output does no harm")
    n = int(website[1])
    if n == 5: return {}
    return {"name": f"Ada Number{'abcdef'[n]}", "job": "CEO", "source": "", "usd": 0.01}
serve(ask)
'''


class Names(unittest.TestCase):
    def test_one_person_written_in_two_ways(self):
        for a, b in (("Zoë Müller", "zoe muller"), ("Müller Zoë", "Zoë Müller"), ("Dr. Ada Byron", "Ada Byron"), ("Bob A. Ray", "Bob Ray"), ("Robert Ray", "Rob Ray"), ("Łukasz Nowak", "Lukasz Nowak")):
            self.assertTrue(bench.same("people", a, b), (a, b))

    def test_two_people(self):
        for a, b in (("Ada Byron", "Ann Byron"), ("Ada Byron", "Ada Lovelace"), ("Ada", "Ada Byron"), ("", "Ada Byron")):
            self.assertFalse(bench.same("people", a, b), (a, b))

    def test_facts_have_to_be_alike(self):
        self.assertTrue(bench.same("company", "town: Paris", "Town:  paris"))
        self.assertFalse(bench.same("company", "town: Paris", "town: Paris 9"))


class Counting(unittest.TestCase):
    def test_votes(self):
        for votes, said in ((["yes", "yes"], "right"), (["no", "no"], "wrong"), (["yes", "no"], None), (["cannot", "cannot"], None), (["yes", "no", "yes"], "right"),
                            (["cannot", "no", "no"], "wrong"), (["yes", "no", "cannot"], "unsettled"), ([], None)):
            self.assertEqual(bench.settled(votes), said, votes)

    def test_statistics(self):
        self.assertEqual(bench.wilson(49, 79), [51, 72])
        self.assertEqual(bench.wilson(0, 0), [0, 0])
        self.assertAlmostEqual(bench.mcnemar(5, 0), 0.0625)
        self.assertEqual(bench.mcnemar(0, 0), 1.0)
        self.assertEqual(bench.mcnemar(3, 3), 1.0)

    def test_the_hardest_case_counts_doubt_for_the_other_tool(self):
        sites = ["a", "b", "c"]
        answers = [dict(website=w, tool=t, answered="1", sure="", seconds="1", usd="", searches="", failed="no") for w in sites for t in ("ours", "other")]
        vote = lambda n, w, by, one, two, three="": dict(question=n, website=w, kind="answer", said_by=by, reader1=one, reader2=two, reader3=three)
        votes = [vote(1, "a", "ours", "yes", "yes"), vote(2, "a", "other", "no", "yes", "cannot"), vote(3, "b", "ours other", "yes", "yes"), vote(4, "c", "ours", "no", "no"), vote(5, "c", "other", "yes", "yes")]
        said = bench.count_people(sites, answers, votes, ["ours", "other"], ("ours",))
        self.assertEqual([one["by_company"] for one in said["tools"]], ["rrw", "urr"])
        self.assertEqual((said["pairs"][0]["only_a"], said["pairs"][0]["only_b"], said["pairs"][0]["hardest"]), (1, 1, [0, 1]))


class Blind(unittest.TestCase):
    def test_no_reader_can_see_who_said_it(self):
        companies = [dict(website=f"w{n}.com", company=f"Firm {n}", country="FR", size="") for n in range(6)]
        answers = {"one": {f"w{n}.com": {"name": f"Ada Number{'abcdef'[n]}"} for n in range(6)}, "two": {"w0.com": {"name": "Numbera Ada"}, "w1.com": {"name": "Bob Ray"}, "w2.com": {}}}
        key = bench.blind("people", companies, answers, "7", 2, [dict(website="old.com", company="Old", country="IT", size="", claim="Eva Known")])
        kinds = [one["kind"] for one in key]
        self.assertEqual((kinds.count("answer"), kinds.count("planted"), kinds.count("known right")), (7, 2, 1))
        self.assertEqual(next(one["by"] for one in key if one["claim"] == "Ada Numbera" and one["kind"] == "answer"), ["one", "two"])
        for one in (one for one in key if one["kind"] == "planted"):
            self.assertNotIn(one["claim"], [other["claim"] for other in key if other["website"] == one["website"] and other["kind"] == "answer"])
        with tempfile.TemporaryDirectory() as folder:
            bench.write_questions(Path(folder) / "q.jsonl", key, "people")
            shown = bench.lines(Path(folder) / "q.jsonl")
        self.assertEqual(set(shown[0]), {"q", "company", "website", "country", "size", "name"})


class Answers(unittest.TestCase):
    def test_json_is_found_wherever_it_lies(self):
        for said in ('```json\n{"name": "Ada Byron", "job": "CEO", "source": "[x](https://a.com/b)"}\n```', {"content": {"name": "Ada Byron", "job": "CEO", "source": "https://a.com/b"}}, [{"x": 1}, {"name": "Ada Byron", "job": "CEO", "source": "https://a.com/b"}]):
            self.assertEqual(adapter.read_answer(said), {"name": "Ada Byron", "job": "CEO", "source": "https://a.com/b"})

    def test_nobody_is_nobody(self):
        for word in ("", "Unknown", "N/A", "null"):
            self.assertEqual(adapter.read_answer(json.dumps({"name": word, "job": "", "source": ""})), {})
        self.assertEqual(adapter.read_answer("  "), {})


class Door(unittest.TestCase):
    def test_same_words_are_paid_once(self):
        asked = []
        give = lambda words: asked.append(words) or door.form([{"url": "https://a.com", "name": "A", "content": "x  y"}])
        door.note = lambda **_: None
        for _ in range(2):
            status, said = door.search("who runs a.com", ask=give)
        self.assertEqual((status, len(asked), said["results"][0]["content"]), (200, 1, "x y"))
        self.assertEqual(door.search("who runs a.com", page=2, ask=give)[1]["results"], [])


class WholeWay(unittest.TestCase):
    """run, judge and score with a made-up tool and made-up readers."""

    def test_run_judge_score(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            for part in ("bench.py", "tools/adapter.py", "people/BRIEF.md"):
                (home / part).parent.mkdir(parents=True, exist_ok=True)
                (home / part).write_bytes((ROOT / part).read_bytes())
            (home / "tools/fake").mkdir()
            (home / "tools/fake/ask.py").write_text(FAKE)
            (home / "tools/fake/tool.json").write_text(json.dumps(dict(name="Fake", version="1", questions=["people"], licence="MIT", needs=[], install="nothing")))
            (home / "c.csv").write_text(COMPANIES)
            call = lambda *words: subprocess.run([sys.executable, "bench.py", *words, "--companies", "c.csv", "--out", "my"], cwd=home, capture_output=True, text=True, check=True).stdout
            call("run", "--tool", "fake")
            self.assertEqual([one["failed"] for one in bench.lines(home / "my/raw/fake.jsonl")], [False] * 6)
            self.assertEqual(call("run", "--tool", "fake"), "")            # nobody is asked twice
            call("judge", "--planted", "2", "--seed", "1")
            key = json.loads((home / "my/judging/KEY-do-not-open.json").read_text())
            for reader in (1, 2):                                           # they differ on the company w1.com
                (home / f"my/judging/answers-1-{reader}.jsonl").write_text("".join(json.dumps(dict(q=one["q"], answer="no" if one["kind"] == "planted" or reader == 2 and one["website"] == "w1.com" else "yes")) + "\n" for one in key))
            self.assertIn("1 questions go to a third reader", call("judge"))
            third = bench.lines(home / "my/judging/questions-third.jsonl")
            (home / "my/judging/answers-third.jsonl").write_text(json.dumps(dict(q=third[0]["q"], answer="no")) + "\n")
            call("judge")
            self.assertNotIn("Ada", (home / "my/votes.csv").read_text() + (home / "my/answers.csv").read_text())
            call("score")
            said = json.loads((home / "my/result.json").read_text())
        self.assertEqual({word: said["tools"][0][word] for word in ("asked", "right", "wrong", "unsettled", "nothing", "usd_per_company")}, dict(asked=6, right=4, wrong=1, unsettled=0, nothing=1, usd_per_company=0.00833))
        self.assertEqual((said["readers"]["planted_wrong"], said["readers"]["caught"]), (2, 2))


    def test_readers_can_be_any_program(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            (home / "brief.md").write_text("Judge.")
            (home / "q.jsonl").write_text("".join(json.dumps(dict(q=n, name="Ada Byron")) + "\n" for n in range(1, 13)))
            (home / "reader.py").write_text("import json, sys\nfor line in sys.stdin:\n    if line.startswith('{'): print(json.dumps(dict(q=json.loads(line)['q'], answer='yes')))\nprint('done, I hope this helps')\n")
            with mock.patch.dict(os.environ, BENCH_READER=f"{sys.executable} {home / 'reader.py'}"), contextlib.redirect_stdout(io.StringIO()):
                bench.read(home / "brief.md", home / "q.jsonl", home / "a.jsonl")
            self.assertEqual([(one["q"], one["answer"]) for one in bench.lines(home / "a.jsonl")], [(n, "yes") for n in range(1, 13)])


class Published(unittest.TestCase):
    """The published numbers come out of the published files."""

    def test_the_draw_and_the_count(self):
        for folder in (path.parent for path in ROOT.glob("*/**/score.py")):
            before = (folder / "result.json").read_bytes() if (folder / "result.json").exists() else None
            for program in ("draw.py", "score.py"):
                if folder.name == "signals" and program == "draw.py":                   # its seed is the public number of drand round 6769171
                    before_draw = (folder / "companies.csv").read_bytes()
                    said = subprocess.run([sys.executable, program, SIGNALS_SEED, "36"], cwd=folder, capture_output=True, text=True)
                    self.assertEqual((said.returncode, before_draw), (0, (folder / "companies.csv").read_bytes()), said.stderr[-500:])
                    continue
                if (folder / "SEED.txt").exists() and program == "draw.py":              # this draw takes its pool and its seed by name
                    self.drawn_again(folder)
                    continue
                if program == "score.py" and (folder / "count.py").exists():             # it runs score.py and adds what was counted besides
                    program = "count.py"
                said = subprocess.run([sys.executable, program], cwd=folder, capture_output=True, text=True)
                self.assertEqual(said.returncode, 0, f"{folder}/{program}: {said.stderr[-500:]}")
                self.assertNotIn("NOT THE SAME", said.stdout, folder)
            if before:
                self.assertEqual(before, (folder / "result.json").read_bytes(), folder)

    def drawn_again(self, folder):
        with tempfile.TemporaryDirectory() as home:
            pool = Path(home) / "pool.csv"
            pool.write_bytes(gzip.decompress((folder / "pool.csv.gz").read_bytes()) if (folder / "pool.csv.gz").exists() else (folder / "pool.csv").read_bytes())
            said = subprocess.run([sys.executable, "draw.py", "pick", (folder / "SEED.txt").read_text().strip(), str(pool), "used.txt"], cwd=folder, capture_output=True, text=True)
        self.assertEqual(said.returncode, 0, said.stderr[-500:])
        self.assertEqual(said.stdout, (folder / "companies.csv").read_text(), folder)


if __name__ == "__main__":
    unittest.main()
