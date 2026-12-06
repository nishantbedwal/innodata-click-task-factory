# Innodata AI Hackathon — Coding Task Factory (`pallets/click`)

Automated Harbor-compatible software engineering benchmark task suite targeting **`pallets/click`** (base commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`), generated and validated using **Harbor Framework (`v0.25.x`)**.

## Validated Benchmark Tasks (5 / 5 Passing)

| # | Task Slug | Target Module | Feature Summary | `harbor lint` | `nop` | `oracle` |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: |
| 1 | `click-echo-json-formatter` | `src/click/termui.py` | Adds `click.echo_json()` structured JSON terminal output helper | PASS | 0 | 1 |
| 2 | `click-choice-case-transform` | `src/click/types.py` | Extends `click.Choice` with value normalization support | PASS | 0 | 1 |
| 3 | `click-option-envvar-delimiter` | `src/click/core.py` | Adds `envvar_delimiter` on `click.Option` for custom envvar splitting | PASS | 0 | 1 |
| 4 | `click-group-command-aliases` | `src/click/core.py` | Adds command aliases routing and help formatting in `click.Group` | PASS | 0 | 1 |
| 5 | `click-envvar-prefix-group` | `src/click/core.py` | Adds `inherit_envvar_prefix` control on `click.Context` | PASS | 0 | 1 |

## Repository Structure

```text
├── generated_tasks/
│   ├── click-echo-json-formatter/
│   ├── click-choice-case-transform/
│   ├── click-option-envvar-delimiter/
│   ├── click-group-command-aliases/
│   └── click-envvar-prefix-group/
├── task_factory.py
├── innodata_track1_click_5tasks.zip
└── README.md
```

## Prerequisites & Task Generation (`task_factory.py`)

- **System & Runtime:** Docker Engine, Python 3.12+, and Harbor CLI (`v0.25.x`)
- **Dependencies:** `google-genai`, `pydantic`, `pyyaml`

```bash
export GEMINI_API_KEY="your_api_key_here"
python task_factory.py
```

## Validation Commands

```bash
harbor lint generated_tasks/<task-slug>
harbor run -p generated_tasks/<task-slug> -a nop -k 1
harbor run -p generated_tasks/<task-slug> -a oracle -k 1
```

## Team

- **Nishant Bedwal** (Team Lead)
- **Ganesh Sohu**
- **Narendra Prajapat**
- **Mohan Singh**
