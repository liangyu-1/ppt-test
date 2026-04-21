from __future__ import annotations

from .aggregator import build_corpus_analysis
from .config import AppConfig
from .llm import OllamaClient
from .parser import parse_ppt_directory
from .renderers import write_outputs


def run_analysis(input_dir: str, output_dir: str, config: AppConfig, client: OllamaClient | None = None) -> list[str]:
    presentations = parse_ppt_directory(input_dir)
    corpus = build_corpus_analysis(presentations)
    llm_client = client or OllamaClient(config.ollama)
    result = llm_client.analyze(corpus, config.analysis.language)
    output_paths = write_outputs(output_dir, result)
    return [str(path) for path in output_paths]

