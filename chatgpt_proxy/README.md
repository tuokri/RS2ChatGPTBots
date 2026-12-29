# chatgpt_proxy

Python server that provides a compact interface to the UnrealScript HTTP client,
and proxies the requests to ChatGPT API.

## Local validation

Run from the Python project directory with Python 3.13, uv and Docker.
The tests use the same TimescaleDB image as CI, an in-memory cache and mocked
external APIs. **Use a disposable database server:** the fixtures create and
forcibly drop `chatgpt_proxy_tests`.

```sh
uv sync --all-extras --dev --frozen
uv build
uv run mypy .
uv run ruff check .
```

To run the test suite in a POSIX shell:

```sh
(
    set -e
    export PGPASSWORD="$(openssl rand -hex 16)"
    export DATABASE_URL=postgresql://postgres@127.0.0.1:55432/
    docker run -d --rm --name proxy-tests -p 127.0.0.1:55432:5432 \
        -e POSTGRES_PASSWORD="$PGPASSWORD" timescale/timescaledb:latest-pg17
    trap 'docker stop proxy-tests' EXIT
    docker exec proxy-tests sh -c 'until pg_isready -h 127.0.0.1 -U postgres; do sleep 1; done'
    uv run pytest -s --cov=chatgpt_proxy --cov-report html:cov_html --cov-report xml:coverage.xml
)
```

## Development TODOs

- [ ] Align the Python project structure with the standard uv layout.
- [ ] Add a reusable Dockerfile and scripts for Windows and Linux to run pytest
  inside a container with the same services as CI.
- [ ] Replace mypy with ty.
- [ ] Configure Ruff to enforce one import per line. See the
  [example Ruff configuration](https://raw.githubusercontent.com/tuokri/rs2wapy/refs/heads/make-async-and-modernize/ruff.toml).
- [ ] Use Conventional Commits syntax for commit messages.
