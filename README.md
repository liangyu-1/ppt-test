# PPT Template Agent

`ppt-template-agent` scans a directory of `.pptx` files, extracts slide structure and coarse layout signals, then asks an Ollama-hosted LLM to infer a common presentation template.

## Usage

```bash
ppt-template-agent analyze ./samples --output-dir ./out --config ./config.toml
```

## Config

```toml
[ollama]
base_url = "http://127.0.0.1:11434"
model = "qwen3:latest"
timeout = 120

[analysis]
language = "zh-CN"
```

## Output

- `分析报告.md`
- `模板草案.md`

