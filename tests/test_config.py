import pytest

from rag.config import Settings

ENV_VARS = ("LLM_PROVIDER", "CLAUDE_MODEL", "ANTHROPIC_API_KEY", "QDRANT_URL")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_defaults_use_claude_haiku() -> None:
    settings = Settings(_env_file=None)

    assert settings.llm_provider == "claude"
    assert settings.claude_model == "claude-haiku-5-5"


def test_environment_overrides_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("QDRANT_URL", "http://qdrant:6333")

    settings = Settings(_env_file=None)

    assert settings.llm_provider == "ollama"
    assert settings.qdrant_url == "http://qdrant:6333"


def test_rejects_unknown_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "something-else")

    with pytest.raises(ValueError):
        Settings(_env_file=None)


@pytest.mark.parametrize(("value", "expected"), [("sk-ant-test", True), ("", False), ("  ", False)])
def test_blank_api_key_counts_as_missing(
    monkeypatch: pytest.MonkeyPatch, value: str, expected: bool
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", value)

    assert Settings(_env_file=None).has_anthropic_api_key is expected
