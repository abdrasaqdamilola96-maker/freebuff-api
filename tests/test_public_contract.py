import os
import unittest
from unittest.mock import patch

from freebuff2api.config import load_settings
from freebuff2api.models import DEFAULT_MODEL, models_response, resolve_model
from freebuff2api.openai_compat import (
    BUFFY_SYSTEM_PROMPT_OPENING,
    normalize_chat_messages,
)
from freebuff2api.sse import decode_sse_data, encode_sse


CONFIG_ENV_KEYS = (
    "FREEBUFF_TOKEN",
    "CODEBUFF_TOKEN",
    "FREEBUFF_API_KEY",
    "OPENAI_API_KEY",
    "FREEBUFF_API_BASE_URL",
    "CODEBUFF_BASE_URL",
    "ZEROCLICK_BASE_URL",
    "FREEBUFF_AD_PROVIDERS",
    "FREEBUFF_TIMEOUT",
    "FREEBUFF_PROXY_ENABLED",
    "FREEBUFF_PROXY_URL",
    "FREEBUFF_DEBUG",
    "FREEBUFF_LOG_LEVEL",
    "FREEBUFF_LOG_BODY_CHARS",
    "FREEBUFF_LOG_COLOR",
    "FREEBUFF_HOST",
    "FREEBUFF_PORT",
    "FREEBUFF_TIMEZONE",
    "FREEBUFF_LOCALE",
    "FREEBUFF_OS",
)


def clean_config_environment(overrides=None):
    environment = dict(os.environ)
    for key in CONFIG_ENV_KEYS:
        environment.pop(key, None)
    environment.update(overrides or {})
    return patch.dict(os.environ, environment, clear=True)


class ConfigTests(unittest.TestCase):
    def test_defaults_are_safe_for_local_development(self):
        with clean_config_environment():
            settings = load_settings()

        self.assertEqual(settings.host, "127.0.0.1")
        self.assertEqual(settings.port, 8000)
        self.assertFalse(settings.proxy_enabled)
        self.assertEqual(settings.codebuff_tokens, ())

    def test_multiple_tokens_are_split_and_trimmed(self):
        with clean_config_environment({"FREEBUFF_TOKEN": "a,b,,"}):
            settings = load_settings()

        self.assertEqual(settings.codebuff_tokens, ("a", "b"))


class ModelTests(unittest.TestCase):
    def test_unknown_model_falls_back_to_default(self):
        self.assertEqual(resolve_model("not-a-real-model"), DEFAULT_MODEL)

    def test_model_response_has_catalog_entries(self):
        response = models_response()
        self.assertEqual(response["object"], "list")
        self.assertIn(
            DEFAULT_MODEL.id,
            {item["id"] for item in response["data"]},
        )


class MessageTests(unittest.TestCase):
    def test_system_prompt_is_added_when_missing(self):
        messages = normalize_chat_messages([{"role": "user", "content": "Hello"}])
        self.assertEqual(messages[0]["role"], "system")
        self.assertTrue(messages[0]["content"].startswith(BUFFY_SYSTEM_PROMPT_OPENING))

    def test_developer_role_is_normalized(self):
        messages = normalize_chat_messages(
            [{"role": "developer", "content": "Be concise"}]
        )
        self.assertEqual(messages[0]["role"], "system")


class SseTests(unittest.TestCase):
    def test_sse_round_trip(self):
        encoded = encode_sse({"choices": []}).decode()
        self.assertEqual(decode_sse_data(encoded.splitlines()[0]), {"choices": []})
        self.assertEqual(decode_sse_data("data: [DONE]"), "[DONE]")


if __name__ == "__main__":
    unittest.main()
