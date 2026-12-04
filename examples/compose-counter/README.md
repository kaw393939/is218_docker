# A web service and a persistent Redis counter

This optional lab adds a long-running application to the book's batch QR generator. It uses Python's standard HTTP server for classroom demonstration, not a production web server. Redis stores an integer in a named volume. The Python client connects to the service name `redis` over Compose's private network; Redis has no published host port.

Run these commands **from the repository root**:

```bash
docker compose -p is218-counter -f examples/compose-counter/compose.yaml up -d --build --wait
curl http://localhost:8081/
curl http://localhost:8081/
docker compose -p is218-counter -f examples/compose-counter/compose.yaml ps
docker compose -p is218-counter -f examples/compose-counter/compose.yaml logs web
```

On PowerShell use `curl.exe` for the commands above. On a new volume the responses contain `"visits": 1` and then `"visits": 2`. A previous run may leave a larger number. `/healthz` checks the Redis connection without increasing visits. Startup health checks wait for Redis; the application also returns HTTP 503 if Redis later becomes unavailable. A Compose startup condition does not supervise the database forever.

```mermaid
flowchart LR
    browser["Host localhost:8081"] --> web["web:8000"]
    web --> redis["redis:6379"]
    redis --> volume[(counter_data)]
```

Inspect the database from inside its own container:

```bash
docker compose -p is218-counter -f examples/compose-counter/compose.yaml exec redis redis-cli GET visits
```

Prove persistence by removing containers and starting them again:

```bash
docker compose -p is218-counter -f examples/compose-counter/compose.yaml down
docker compose -p is218-counter -f examples/compose-counter/compose.yaml up -d --wait
curl http://localhost:8081/
```

The next response increments the saved count. `down` removes this project's containers and network while retaining its named volume.

Try a controlled failure: stop Redis, request `/`, observe HTTP 503, then restart Redis. Use `curl -i` (or `curl.exe -i`) to see the HTTP status.

```bash
docker compose -p is218-counter -f examples/compose-counter/compose.yaml stop redis
curl -i http://localhost:8081/
docker compose -p is218-counter -f examples/compose-counter/compose.yaml start redis
```

**Cleanup:** the first command below keeps the count. Only use the second command when you intend to delete this lab's saved count permanently.

```bash
docker compose -p is218-counter -f examples/compose-counter/compose.yaml down
# Destructive: deletes this lab's counter_data volume and its count.
docker compose -p is218-counter -f examples/compose-counter/compose.yaml down -v
```

For a new exercise, explain why `REDIS_HOST=localhost` would fail inside `web`, why publishing Redis's port is unnecessary here, and why HTTP readiness differs from a running container. If host port 8081 is occupied, edit only the first port number in `compose.yaml` and use that port in your browser.

References: [Compose networking](https://docs.docker.com/compose/how-tos/networking/), [startup order](https://docs.docker.com/compose/how-tos/startup-order/), [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).
