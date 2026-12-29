#!/bin/bash
set -e; cd $HOME/bench-company/env; sudo -n docker run --rm -v $PWD:/e alpine rm -rf /e/fe /e/fe-src; git clone -q https://github.com/firecrawl/fire-enrich fe-src 2>/dev/null || true; git -C fe-src checkout -q 4ce8ba2fcf8a65578208e2caa729b47bca0ab5ac
mkdir -p fe/src/app/fire-enrich; cp -r fe-src/lib fe-src/tsconfig.json fe/src/; mkdir -p fe/app/fire-enrich; # the open-source server does not know the word highlights, which only its paid cloud does; fire-enrich sends highlights: false (switched off), so leaving it out changes nothing
sed -i 's/{ limit, highlights: false }/{ limit }/' fe/src/lib/services/firecrawl.ts; ! grep -q highlights fe/src/lib/services/firecrawl.ts
cp fe-src/app/fire-enrich/skip-list.txt fe/app/fire-enrich/
echo '{"name":"fe","private":true,"dependencies":{"openai":"4.104.0","zod":"3.25.76","@mendable/firecrawl-js":"4.51.0","tsx":"4.20.6"}}' > fe/package.json
sudo -n docker run --rm -v $PWD/fe:/fe -w /fe node:22-slim npm install --ignore-scripts --no-audit --no-fund 2>&1 | tail -3
grep -rhoE "FIRECRAWL_API_URL|FIRECRAWL_API_BASE" fe/node_modules/@mendable/firecrawl-js/dist | sort | uniq -c; rm -rf fe-src; du -sh fe
