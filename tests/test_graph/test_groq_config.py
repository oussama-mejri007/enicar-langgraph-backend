from app.config import AppConfig


def test_app_config_resolves_groq_defaults() -> None:
    cfg = AppConfig(groq_api_key="gsk-test", postgres_password="pw", _env_file=None)  # type: ignore[call-arg]
    assert cfg.resolved_llm_api_key == "gsk-test"
    assert cfg.resolved_llm_base_url == "https://api.groq.com/openai/v1"
    assert cfg.resolved_llm_model == "openai/gpt-oss-120b"


def test_app_config_falls_back_to_openai() -> None:
    cfg = AppConfig(openai_api_key="sk-test", postgres_password="pw", _env_file=None)  # type: ignore[call-arg]
    assert cfg.resolved_llm_api_key == "sk-test"
    assert cfg.resolved_llm_base_url is None
    assert cfg.resolved_llm_model == "gpt-4o-mini"
