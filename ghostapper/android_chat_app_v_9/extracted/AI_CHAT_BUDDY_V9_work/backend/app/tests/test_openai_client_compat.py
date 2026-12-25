from app import openai_client
from app.config import settings


def test_generate_reply_falls_back_to_chat_completions(monkeypatch):
    class FakeUsage:
        def model_dump(self):
            return {"prompt_tokens": 10, "completion_tokens": 4}

    class FakeMessage:
        content = "fallback success"

    class FakeChoice:
        message = FakeMessage()

    class FakeResponse:
        usage = FakeUsage()
        choices = [FakeChoice()]

    class FakeCompletions:
        @staticmethod
        def create(model, messages):
            assert model == settings.openai_model
            assert messages[-1]["role"] == "user"
            return FakeResponse()

    class FakeChat:
        completions = FakeCompletions()

    class FakeClient:
        chat = FakeChat()

    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setattr(openai_client, "OpenAI", lambda api_key: FakeClient())

    text, usage, safety = openai_client.generate_reply("hello", [])

    assert text == "fallback success"
    assert usage == {"prompt_tokens": 10, "completion_tokens": 4}
    assert safety.status == "SUCCESS"


def test_generate_reply_returns_structured_failure_on_sdk_error(monkeypatch):
    class FakeCompletions:
        @staticmethod
        def create(model, messages):
            raise RuntimeError("boom")

    class FakeChat:
        completions = FakeCompletions()

    class FakeClient:
        chat = FakeChat()

    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setattr(openai_client, "OpenAI", lambda api_key: FakeClient())

    text, usage, safety = openai_client.generate_reply("hello", [])

    assert text is None
    assert usage == {}
    assert safety.status == "FAILED"
    assert "boom" in safety.message
