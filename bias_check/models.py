"""Picks the AI model that does the work. Settings come from environment variables."""
import os


def make_model(role):
    """role is "JUDGE" (scores answers) or "CHATBOT" (the model being tested).

    <ROLE>=ollama:llama3.1   a free model running on your own computer
    <ROLE>=openai:<model>    a paid OpenAI model, needs OPENAI_API_KEY
    """
    setting = os.environ.get(role, "")
    provider, _, name = setting.partition(":")
    if provider == "ollama" and name:
        from deepeval.models import OllamaModel
        return OllamaModel(model=name, temperature=0)
    if provider == "openai" and name:
        if not os.environ.get("OPENAI_API_KEY"):
            raise SystemExit("Set OPENAI_API_KEY to use an OpenAI model.")
        from deepeval.models import GPTModel
        return GPTModel(model=name)
    raise SystemExit(f"Set {role} to a model, for example {role}=ollama:llama3.1 (see the README).")
