from __future__ import annotations

from importlib import resources
import json
from urllib import error, request

from .config import OllamaConfig
from .schema import CorpusTemplateAnalysis, LLMAnalysisResult


class OllamaClientError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, config: OllamaConfig) -> None:
        self._config = config

    def analyze(self, corpus: CorpusTemplateAnalysis, language: str) -> LLMAnalysisResult:
        if not self._config.base_url or not self._config.model:
            raise OllamaClientError("Ollama configuration is incomplete. base_url and model are required.")

        prompt = _build_prompt(corpus, language)
        payload = {
            "model": self._config.model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": _load_prompt("system.txt")},
                {"role": "user", "content": prompt},
            ],
        }
        body = json.dumps(payload).encode("utf-8")
        url = self._config.base_url.rstrip("/") + "/api/chat"
        http_request = request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        timeout = self._config.timeout
        try:
            with request.urlopen(http_request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
        except error.URLError as exc:
            raise OllamaClientError(f"Failed to reach Ollama endpoint: {exc}") from exc

        try:
            decoded = json.loads(raw)
            content = decoded["message"]["content"]
            result = json.loads(content)
        except (KeyError, json.JSONDecodeError) as exc:
            raise OllamaClientError("Invalid response received from Ollama.") from exc

        return LLMAnalysisResult(
            report_markdown=str(result.get("report_markdown", "")).strip(),
            template_markdown=str(result.get("template_markdown", "")).strip(),
            warnings=[str(item) for item in result.get("warnings", [])],
        )


def _build_prompt(corpus: CorpusTemplateAnalysis, language: str) -> str:
    payload = json.dumps(corpus.to_prompt_payload(), ensure_ascii=False, indent=2)
    template = _load_prompt("user.txt")
    return template.format(language=language, payload=payload)


def _load_prompt(name: str) -> str:
    return resources.files("ppt_template_agent").joinpath("prompts", name).read_text(encoding="utf-8")

