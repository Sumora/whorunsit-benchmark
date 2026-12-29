# How the tools were run on 29 December
Each tool sat in its own Docker container in one closed network. You do not need this to try a tool; `python3 bench.py run` is enough. It is here so that you can see and repeat exactly what we did.

| File | What it does |
|---|---|
| `gateway.py` | the one door out to the model (gemini-3.5-flash-lite at Google Cloud) and to the search (Linkup, answered in SearXNG's form). It counts what each tool spends. No tool sees a key of ours, except our own finder |
| `dns.py` | leads LinkedIn, X, Facebook and other websites that forbid programs nowhere |
| `gw.sh`, `up.sh` | start these two and one container for each tool |
| `main.sh`, `used.py` | the run, and the count of our searches that ends it |

The folder on that server was `/mnt/swarm/tmp/bench-people`: change it, and put your own keys into `secret/`.

## The images
```
# bench-people-gw
FROM python:3.11-slim
RUN pip install --no-cache-dir google-auth requests
COPY gateway.py /gateway.py
CMD ["python","-u","/gateway.py"]

# bench-people-sumora (also used for whorunsit, which comes with it at 0.1.1)
FROM python:3.12-slim
RUN apt-get update -qq && apt-get install -yqq git && pip install --no-cache-dir "people-finder[vertex] @ git+https://github.com/Sumora/people-api@2645fa309dcac7ad28d597082ca31258736fbda4#subdirectory=finder"

# bench-people-ceo
FROM python:3.12-slim
RUN apt-get update -qq && apt-get install -yqq git && pip install --no-cache-dir requests openai && git clone -q https://github.com/Aboodseada1/CEO-Finder /ceo && git -C /ceo checkout -q 5ee0ca2ae30514d56aebd6de1d1b35fdcfa69ede

# bench-people-sgai
FROM python:3.12-slim
RUN pip install --no-cache-dir scrapegraphai==2.3.1 playwright
RUN apt-get update -qq && apt-get install -yqq libatomic1 && python -m playwright install --with-deps --only-shell chromium

# bench-people-gptr (tried, not in the numbers)
FROM python:3.12-slim
RUN pip install --no-cache-dir gpt-researcher==0.17.0
```
Ready-made: `localdeepresearch/local-deep-research:2.1.1`, `itzcrazykns1337/vane:slim-v1.12.2` (tried, not in the numbers), `python:3.12-slim` for Treg.
