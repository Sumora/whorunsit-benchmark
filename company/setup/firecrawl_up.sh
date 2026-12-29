#!/bin/bash
# Firecrawl as its own docker-compose.yaml runs it (API, Playwright, Redis, RabbitMQ, Postgres), in the test's own network. Its search is a SearXNG; ours behaves like one and asks Linkup.
set -e; cd $HOME/bench-company; D="sudo -n docker"; NET="--network bench-company --dns 172.29.78.53"
$D rm -f bc-fc-api bc-fc-play bc-fc-redis bc-fc-rabbit bc-fc-pg >/dev/null 2>&1 || true
$D run -d --name bc-fc-redis $NET --network-alias redis redis:alpine redis-server --bind 0.0.0.0 >/dev/null
$D run -d --name bc-fc-rabbit $NET --network-alias rabbitmq rabbitmq:3-management >/dev/null
$D run -d --name bc-fc-pg $NET --network-alias nuq-postgres -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=postgres ghcr.io/firecrawl/nuq-postgres:latest >/dev/null
$D run -d --name bc-fc-play $NET --network-alias playwright-service --cap-drop ALL --security-opt no-new-privileges:true --memory 4g --tmpfs /tmp/.cache:noexec,nosuid,size=1g -e PORT=3000 -e MAX_CONCURRENT_PAGES=10 ghcr.io/firecrawl/playwright-service:latest >/dev/null
sleep 12; for i in $(seq 40); do $D exec -u rabbitmq bc-fc-rabbit rabbitmq-diagnostics -q check_running >/dev/null 2>&1 && break; sleep 3; done
$D run -d --name bc-fc-api $NET --ip 172.29.78.70 --network-alias api --memory 8g --cpus 4 --ulimit nofile=65535:65535 -e HOST=0.0.0.0 -e PORT=3002 -e WORKER_PORT=3005 -e ENV=local -e USE_DB_AUTHENTICATION=false \
  -e REDIS_URL=redis://redis:6379 -e REDIS_RATE_LIMIT_URL=redis://redis:6379 -e PLAYWRIGHT_MICROSERVICE_URL=http://playwright-service:3000/scrape -e NUQ_RABBITMQ_URL=amqp://rabbitmq:5672 \
  -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=postgres -e POSTGRES_HOST=nuq-postgres -e POSTGRES_PORT=5432 -e NUM_WORKERS_PER_QUEUE=8 -e CRAWL_CONCURRENT_REQUESTS=10 -e MAX_CONCURRENT_JOBS=5 -e BROWSER_POOL_SIZE=5 \
  -e SEARXNG_ENDPOINT=http://172.29.78.90:9000/fire-enrich -e HARNESS_STARTUP_TIMEOUT_MS=120000 ghcr.io/firecrawl/firecrawl:latest node dist/src/harness.js --start-docker >/dev/null
for c in bc-fc-api bc-fc-play bc-fc-redis bc-fc-rabbit bc-fc-pg; do bash farm/shut_meta.sh $c || echo "no net shut for $c"; done
sleep 25; $D ps -a --filter name=bc-fc --format "{{.Names}} {{.Status}}"; $D logs bc-fc-api 2>&1 | tail -12
