# Freebuff API Adapter

This is the self-hosted OpenAI-compatible adapter that turns a valid Freebuff/Codebuff Bearer token into a local API.

## Setup

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set:

```dotenv
FREEBUFF_TOKEN=your_token_without_the_Bearer_prefix
```

Never commit `.env` and never paste the token into chat.

## Run

```sh
python main.py
```

The default bind is `127.0.0.1:8000`. Test it with:

```sh
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/v1/models
```

## Checks

```sh
python -m compileall -q .
python -m unittest discover -s tests -p 'test_*.py' -v
```

The fix in this package initializes the upstream trace session id before the request try-block, so the model-locked fallback path cannot hit an unbound local variable.
