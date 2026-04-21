from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(slots=True)
class OllamaConfig:
    base_url: str = ""
    model: str = ""
    timeout: int = 120


@dataclass(slots=True)
class AnalysisConfig:
    language: str = "zh-CN"


@dataclass(slots=True)
class AppConfig:
    ollama: OllamaConfig
    analysis: AnalysisConfig


def load_config(path: str | None) -> AppConfig:
    if path is None:
        return AppConfig(ollama=OllamaConfig(), analysis=AnalysisConfig())

    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with config_path.open("rb") as handle:
        data = tomllib.load(handle)

    ollama_data = data.get("ollama", {})
    analysis_data = data.get("analysis", {})
    return AppConfig(
        ollama=OllamaConfig(
            base_url=str(ollama_data.get("base_url", "")),
            model=str(ollama_data.get("model", "")),
            timeout=int(ollama_data.get("timeout", 120)),
        ),
        analysis=AnalysisConfig(
            language=str(analysis_data.get("language", "zh-CN")),
        ),
    )

