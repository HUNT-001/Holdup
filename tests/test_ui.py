from streamlit.testing.v1 import AppTest

from holdup.llm import LLM


def fake_json(self, system, user):
    if "<deck" in user:
        return {"claims": [{"claim": "Owners pay $199 and save $5", "quote": "will pay $199 per month"}]}
    return {"findings": [{"id": "C1", "verdict": "contradicted", "reasoning": "$40, not $199.",
                          "evidence": "I could justify $40 a month"}]}


def button(at, label):
    return next(b for b in at.button if b.label == label)


def start(monkeypatch):
    monkeypatch.setattr(LLM, "json", fake_json)
    monkeypatch.setenv("GROQ_API_KEY", "test")
    return AppTest.from_file("../holdup/app.py", default_timeout=30).run()


def test_full_flow_with_both_checkpoints(monkeypatch):
    at = start(monkeypatch)
    at.toggle[0].set_value(True).run()
    button(at, "Extract claims").click().run()
    button(at, "Check approved claims").click().run()
    assert at.session_state.findings[0]["verdict"] == "contradicted"
    at.text_input(key="noteC1").input("That was one owner").run()
    at.button(key="xC1").click().run()
    assert at.session_state.findings[0]["founder_comment"] == "That was one owner"
    at.button(key="aC1").click().run()
    assert at.session_state.findings[0]["decision"] == "accept"
    button(at, "Check approved claims").click().run()
    assert at.text_input(key="noteC1").value == ""
    assert not at.exception


def test_missing_deck_shows_an_error(monkeypatch):
    at = start(monkeypatch)
    button(at, "Extract claims").click().run()
    assert at.error and not at.exception


def test_server_secret_is_used(monkeypatch, tmp_path):
    monkeypatch.setattr(LLM, "json", fake_json)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    at = AppTest.from_file("../holdup/app.py", default_timeout=30)
    at.secrets["GROQ_API_KEY"] = "from-secrets"
    at.run()
    at.toggle[0].set_value(True).run()
    button(at, "Extract claims").click().run()
    assert not at.error and at.session_state.llm.api_key == "from-secrets"


def test_oversized_evidence_fails_before_any_model_call(monkeypatch):
    calls = []
    monkeypatch.setattr(LLM, "json", lambda *a: calls.append(1))
    monkeypatch.setattr("holdup.core.MAX_CHARS", 100)
    at = start(monkeypatch)
    at.toggle[0].set_value(True).run()
    button(at, "Extract claims").click().run()
    assert at.error and not calls
