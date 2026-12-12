# freebuff2api

Free, self-hosted OpenAI-compatible adapter that turns your Freebuff/Codebuff
token into a local LLM API. Unlimited DeepSeek V4 Flash baseline with
on-demand switching to premium models like GPT-5.6 Luna.

> This project is an unofficial adapter. You need a valid Freebuff/Codebuff
> Bearer token and must follow the upstream service's terms and policies.

## Features

- `GET /healthz` health endpoint
- `GET /v1/models` model catalog
- `POST /v1/chat/completions` OpenAI-compatible non-streaming and streaming chat
- Optional local API-key authentication
- Multiple upstream tokens with simple account pooling
- Explicit proxy configuration; system `HTTP_PROXY`/`HTTPS_PROXY` are not used

## Requirements

- Python 3.11+
- A valid Freebuff/Codebuff Bearer token

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
cp .env.example .env
```

Edit `.env` and set `FREEBUFF_TOKEN`. The token must not include the `Bearer `
prefix. Multiple tokens can be comma-separated:

```dotenv
FREEBUFF_TOKEN=token-a,token-b
```

Start the server:

```bash
python main.py
# or, after installing the package:
freebuff2api
```

The default safe local bind is `127.0.0.1:8000`. Set
`FREEBUFF_HOST=0.0.0.0` only when external/container access is intentional.

## Configuration

All configuration is read from environment variables or `.env`:

| Variable | Default | Description |
|---|---:|---|
| `FREEBUFF_TOKEN` | — | Required upstream Bearer token(s), comma-separated |
| `FREEBUFF_API_KEY` | empty | Optional local API key |
| `FREEBUFF_API_BASE_URL` | `https://www.codebuff.com` | Upstream API root |
| `FREEBUFF_AD_PROVIDERS` | `gravity,zeroclick` | Ad provider attempt order |
| `FREEBUFF_TIMEOUT` | `60` | Upstream timeout in seconds |
| `FREEBUFF_PROXY_ENABLED` | `false` | Enable configured upstream proxy |
| `FREEBUFF_PROXY_URL` | empty | HTTP/HTTPS/SOCKS proxy URL |
| `FREEBUFF_DEBUG` | `false` | Verbose request/response diagnostics |
| `FREEBUFF_LOG_LEVEL` | `INFO` | Log level |
| `FREEBUFF_LOG_BODY_CHARS` | `2000` | Maximum logged body characters; `0` disables truncation |
| `FREEBUFF_LOG_COLOR` | `true` | ANSI-colored logs |
| `FREEBUFF_HOST` | `127.0.0.1` | Bind address |
| `FREEBUFF_PORT` | `8000` | Bind port |
| `FREEBUFF_TIMEZONE` | `Asia/Shanghai` | Upstream client metadata |
| `FREEBUFF_LOCALE` | `zh-CN` | Upstream client metadata |
| `FREEBUFF_OS` | `windows` | Upstream client metadata |

For debugging, use `FREEBUFF_DEBUG=true` and optionally set
`FREEBUFF_LOG_LEVEL=DEBUG`. Avoid sharing debug logs because request contents
may contain sensitive prompts.

## API examples

Without `FREEBUFF_API_KEY`:

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/v1/models
curl http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "deepseek/deepseek-v4-flash",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": false
  }'
```

If `FREEBUFF_API_KEY` is configured, add:

```bash
-H 'Authorization: Bearer YOUR_LOCAL_API_KEY'
```

Streaming example:

```bash
curl -N http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "deepseek/deepseek-v4-flash",
    "messages": [{"role": "user", "content": "Write a Python quicksort"}],
    "stream": true
  }'
```

## Available models

The adapter exposes the model catalog declared in `freebuff2api/models.py` and
filters it against upstream availability when possible. The default model is
`deepseek/deepseek-v4-flash`.

## Development checks

Run the repository checks before committing:

```bash
python -m compileall -q .
python -m unittest discover -s tests -p 'test_*.py' -v
```

This repository intentionally excludes `.env`, caches, build artifacts, local
backups, and other secret-bearing files through `.gitignore`.

## Security notes

- Never commit `.env` or real Bearer/API keys.
- If a secret was ever committed, rotate it; deleting the file is not enough
  because Git history may still contain it.
- Keep the service bound to localhost unless remote access is protected by a
  firewall and a proper reverse proxy/TLS setup.

## License

No license has been selected yet. Add a `LICENSE` file before publishing if you
intend others to reuse the code.

## Disclaimer

Freebuff, Codebuff, and referenced upstream services are trademarks or services
of their respective owners. This adapter is independent and provided as-is.
