import os
import json
import time
import shutil
import subprocess
from pathlib import Path
from google import genai
from google.genai import types

REPO_URL = "https://github.com/pallets/click.git"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
REPO_DIR = Path("repo_click")
OUT_TASKS_DIR = Path("generated_tasks")

TASK_BLUEPRINTS = [
    {
        "slug": "click-echo-json-formatter",
        "target_file": "src/click/termui.py",
        "focus_markers": ["def echo(", "def secho("],
        "existing_test": "tests/test_termui.py",
        "domain": "Terminal output formatting & structured CLI output",
        "seed_concept": "Add `click.echo_json(data, indent=2, sort_keys=False, file=None, err=False, color=None)` helper in `src/click/termui.py` and export `echo_json` in `src/click/__init__.py`."
    },
    {
        "slug": "click-choice-case-transform",
        "target_file": "src/click/types.py",
        "focus_markers": ["class Choice("],
        "existing_test": "tests/test_arguments.py",
        "domain": "Parameter type validation & value normalization",
        "seed_concept": "Extend `click.Choice.__init__` with `normalize`."
    },
    {
        "slug": "click-option-envvar-delimiter",
        "target_file": "src/click/core.py",
        "focus_markers": ["class Option(Parameter):", "rv = super().resolve_envvar_value"],
        "existing_test": "tests/test_options.py",
        "domain": "Option environment variable parsing & multi-value handling",
        "seed_concept": "Add `envvar_delimiter: str | None = None` to `click.Option.__init__` (stored as `self.envvar_delimiter = envvar_delimiter`, NOT passed to `super().__init__`). In `Option.resolve_envvar_value` / `Option.value_from_envvar`, when `self.envvar_delimiter` is set and an envvar string is found, split the string by `self.envvar_delimiter` (e.g. `rv.split(self.envvar_delimiter)`) instead of whitespace splitting when `multiple` or `nargs != 1`."
    },
    {
        "slug": "click-group-command-aliases",
        "target_file": "src/click/core.py",
        "focus_markers": ["class Command:", "class Group(Command):", "def add_command(", "def get_command(", "def format_commands("],
        "existing_test": "tests/test_commands.py",
        "domain": "Multi-command routing & alias resolution",
        "seed_concept": "Add `aliases: cabc.Sequence[str] | None = None` to `click.Command.__init__` (stored as `self.aliases = list(aliases) if aliases else []`). In `Group`, store/lookup command aliases in `add_command` and `get_command` so invoking any alias resolves to the registered `Command`, and include aliases in `Group.format_commands`."
    },
    {
        "slug": "click-envvar-prefix-group",
        "target_file": "src/click/core.py",
        "focus_markers": ["class Context:", "def _make_sub_context(", "def make_context("],
        "existing_test": "tests/test_context.py",
        "domain": "Context configuration & environment variable inheritance",
        "seed_concept": "Add `inherit_envvar_prefix: bool = True` to `click.Context.__init__` (stored as `self.inherit_envvar_prefix = inherit_envvar_prefix`). In `Context.__init__` / `_make_sub_context`, when `parent is not None` and `auto_envvar_prefix is None` and `parent.auto_envvar_prefix is not None` and `info_name is not None`, inherit `f'{parent.auto_envvar_prefix}_{info_name.upper()}'` only if `inherit_envvar_prefix` is True (otherwise keep `None`)."
    }
]

DOCKERFILE_TEMPLATE = f"""FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN git clone {REPO_URL} /app && \\
    git checkout {BASE_COMMIT} && \\
    pip install --no-cache-dir -e . && \\
    pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5
"""

TESTS_DOCKERFILE_TEMPLATE = f"""FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN git clone {REPO_URL} /app && \\
    git checkout {BASE_COMMIT} && \\
    pip install --no-cache-dir -e . && \\
    pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5

COPY . /tests/
"""

def read_focused_source(rel_path: str, markers: list[str], window: int = 8000) -> str:
    text = (REPO_DIR / rel_path).read_text(encoding="utf-8")
    if not markers:
        return text[:20000]
    chunks = []
    for m in markers:
        idx = text.find(m)
        if idx != -1:
            start = max(0, idx - 400)
            end = min(len(text), idx + window)
            chunks.append(f"--- Snippet around `{m}` ---\n" + text[start:end])
    return "\n\n".join(chunks) if chunks else text[:20000]

def generate_task_spec(client: genai.Client, blueprint: dict, error_feedback: str = "") -> dict:
    source_code = read_focused_source(blueprint["target_file"], blueprint.get("focus_markers", []))
    init_code = (REPO_DIR / "src/click/__init__.py").read_text(encoding="utf-8")

    prompt = (
        f"You are an expert software engineering benchmark designer creating a Harbor v0.25.x coding task for `pallets/click` at commit `{BASE_COMMIT}`.\n\n"
        f"Target Module: `{blueprint['target_file']}`\n"
        f"Existing Regression Test File: `{blueprint['existing_test']}`\n"
        f"Domain: {blueprint['domain']}\n"
        f"Feature Goal: {blueprint['seed_concept']}\n\n"
        f"Full `src/click/__init__.py`:\n{init_code}\n\n"
        f"Exact target sections from `{blueprint['target_file']}`:\n{source_code}\n\n"
        f"{'PREVIOUS ATTEMPT FAILED VALIDATION WITH THIS ERROR. FIX IT CAREFULLY:' + chr(10) + error_feedback if error_feedback else ''}\n\n"
        "Return strict JSON with these exact keys:\n"
        "1. 'title': Short human-readable title.\n"
        "2. 'description': One-line task description for task.toml.\n"
        "3. 'instruction_md': Complete, unambiguous Markdown specification for the developer/agent (must NOT leak internal solution code, must clearly specify class/function signatures, edge cases, and expected behavior).\n"
        "4. 'apply_patch_py': A standalone Python script (using `pathlib.Path`) that modifies `/app/src/click/...` cleanly. CRITICAL: Every string replacement MUST use `assert old in content, 'Anchor not found'` before `content.replace(old, new, 1)` so it NEVER fails silently! Copy exact anchors verbatim from the snippets above.\n"
        "5. 'test_outputs_py': A complete `pytest` file (`/tests/test_outputs.py`) with 3-4 focused `CliRunner` tests (`from click.testing import CliRunner`) covering normal usage and edge cases.\n"
        "6. 'fail_to_pass_tests': List of pytest node IDs in `/tests/test_outputs.py`.\n"
        "7. 'pass_to_pass_tests': List of existing regression test file paths to run.\n\n"
        "Strict Rules:\n"
        f"- Existing tests in `/app/{blueprint['existing_test']}` MUST continue to pass without modification.\n"
        f"- Before patch (`nop`), `/tests/test_outputs.py` MUST fail while `/app/{blueprint['existing_test']}` passes.\n"
        f"- After patch (`oracle`), BOTH `/app/{blueprint['existing_test']}` and `/tests/test_outputs.py` MUST pass.\n"
        "- Do NOT use unescaped backslashes in Python strings; use raw strings `r'...'` if regex is needed.\n"
    )

    for model_name in ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-pro"]:
        for wait_sec in [5, 15, 30]:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2,
                        max_output_tokens=8192,
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                if "503" in str(e) or "429" in str(e):
                    print(f"    ({model_name} busy, waiting {wait_sec}s...)")
                    time.sleep(wait_sec)
                elif "404" in str(e):
                    break
                else:
                    raise
    raise RuntimeError("All candidate models busy or unavailable")

def write_harbor_package(blueprint: dict, spec: dict) -> Path:
    compile(spec["apply_patch_py"], "apply_patch.py", "exec")
    compile(spec["test_outputs_py"], "test_outputs.py", "exec")

    slug = blueprint["slug"]
    task_dir = OUT_TASKS_DIR / slug
    if task_dir.exists():
        shutil.rmtree(task_dir)

    (task_dir / "environment").mkdir(parents=True)
    (task_dir / "solution").mkdir(parents=True)
    (task_dir / "tests").mkdir(parents=True)

    task_toml = (
        'schema_version = "1.4"\n'
        'artifacts = []\n\n'
        '[task]\n'
        f'name = "innodata/{slug}"\n'
        'version = "1.0.0"\n'
        f'description = {json.dumps(spec["description"])}\n'
        'authors = [{ name = "Innodata Track1 Factory" }]\n'
        'keywords = ["python", "cli", "click", "feature-development"]\n\n'
        '[metadata]\n'
        f'repository = "{REPO_URL}"\n'
        f'base_commit = "{BASE_COMMIT}"\n'
        'license = "BSD-3-Clause"\n'
        f'domain = {json.dumps(blueprint["domain"])}\n\n'
        '[verifier]\n'
        'timeout_sec = 600.0\n'
        'environment_mode = "shared"\n'
        'collect = []\n\n'
        '[verifier.env]\n\n'
        '[agent]\n'
        'timeout_sec = 600.0\n\n'
        '[environment]\n'
        'network_mode = "public"\n'
        'build_timeout_sec = 600.0\n'
        'os = "linux"\n'
        'mcp_servers = []\n\n'
        '[environment.env]\n\n'
        '[solution.env]\n'
    )
    (task_dir / "task.toml").write_text(task_toml, encoding="utf-8")
    (task_dir / "instruction.md").write_text(spec["instruction_md"].strip() + "\n", encoding="utf-8")
    (task_dir / "environment" / "Dockerfile").write_text(DOCKERFILE_TEMPLATE, encoding="utf-8")

    (task_dir / "solution" / "apply_patch.py").write_text(spec["apply_patch_py"], encoding="utf-8")
    solve_sh = "#!/bin/bash\nset -euo pipefail\ncd /app\npython3 /solution/apply_patch.py\n"
    solve_path = task_dir / "solution" / "solve.sh"
    solve_path.write_text(solve_sh, encoding="utf-8")
    solve_path.chmod(0o755)

    (task_dir / "tests" / "Dockerfile").write_text(TESTS_DOCKERFILE_TEMPLATE, encoding="utf-8")
    (task_dir / "tests" / "test_outputs.py").write_text(spec["test_outputs_py"], encoding="utf-8")
    (task_dir / "tests" / "fail_to_pass.json").write_text(
        json.dumps(spec["fail_to_pass_tests"], indent=2) + "\n", encoding="utf-8"
    )
    (task_dir / "tests" / "pass_to_pass.json").write_text(
        json.dumps(spec["pass_to_pass_tests"], indent=2) + "\n", encoding="utf-8"
    )

    existing_test_path = f"/app/{blueprint['existing_test']}"
    test_sh = (
        "#!/bin/bash\nset -u\nmkdir -p /logs/verifier\n\n"
        f"if ! pytest {existing_test_path} -q; then\n"
        '    echo "Regression tests failed"\n'
        "    echo 0 > /logs/verifier/reward.txt\n"
        "    exit 0\n"
        "fi\n\n"
        "if pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA; then\n"
        "    echo 1 > /logs/verifier/reward.txt\n"
        "else\n"
        "    echo 0 > /logs/verifier/reward.txt\n"
        "fi\n"
    )
    test_sh_path = task_dir / "tests" / "test.sh"
    test_sh_path.write_text(test_sh, encoding="utf-8")
    test_sh_path.chmod(0o755)

    return task_dir

def run_cmd(cmd: list[str]) -> tuple[int, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + "\n" + proc.stderr

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment!")

    client = genai.Client(api_key=api_key)
    OUT_TASKS_DIR.mkdir(exist_ok=True)
    Path("validation_logs").mkdir(exist_ok=True)

    already_passed = {"click-echo-json-formatter", "click-choice-case-transform"}

    for idx, bp in enumerate(TASK_BLUEPRINTS, 1):
        if bp["slug"] in already_passed:
            print(f"\n=== [{idx}/5] Skipping already-validated task: {bp['slug']} ===")
            continue

        print(f"\n=== [{idx}/5] Generating task: {bp['slug']} ===")
        feedback = ""
        for attempt in range(1, 4):
            print(f"  -> Attempt {attempt}...")
            try:
                spec = generate_task_spec(client, bp, feedback)
                task_dir = write_harbor_package(bp, spec)

                toml_file = task_dir / "task.toml"
                toml_file.write_text(toml_file.read_text().replace('environment_mode = "shared"', 'environment_mode = "shared"'))
                rc_lint, out_lint = run_cmd(["harbor", "lint", str(task_dir)])
                toml_file.write_text(toml_file.read_text().replace('environment_mode = "shared"', 'environment_mode = "shared"'))
                if rc_lint != 0:
                    feedback = f"harbor lint failed:\n{out_lint[-2000:]}"
                    print(f"  [!] Lint failed: {out_lint[-300:]}")
                    continue

                nop_out = Path("validation_logs") / f"{bp['slug']}_nop"
                if nop_out.exists():
                    shutil.rmtree(nop_out)
                rc_nop, out_nop = run_cmd([
                    "harbor", "run", "-p", str(task_dir),
                    "-a", "nop", "-k", "1", "-o", str(nop_out), "--no-delete", "-y"
                ])

                ora_out = Path("validation_logs") / f"{bp['slug']}_oracle"
                if ora_out.exists():
                    shutil.rmtree(ora_out)
                rc_ora, out_ora = run_cmd([
                    "harbor", "run", "-p", str(task_dir),
                    "-a", "oracle", "-k", "1", "-o", str(ora_out), "--no-delete", "-y"
                ])

                nop_rewards = list(nop_out.rglob("reward.txt"))
                ora_rewards = list(ora_out.rglob("reward.txt"))
                nop_val = nop_rewards[0].read_text().strip() if nop_rewards else "MISSING"
                ora_val = ora_rewards[0].read_text().strip() if ora_rewards else "MISSING"

                print(f"  -> Validation Result: nop={nop_val} (expected 0), oracle={ora_val} (expected 1)")

                if nop_val == "0" and ora_val == "1":
                    print(f"  [OK] {bp['slug']} PASSED full Harbor matrix!")
                    break
                else:
                    verifier_logs = "\n".join(
                        p.read_text(encoding="utf-8", errors="ignore")[-1500:]
                        for p in ora_out.rglob("test-stdout.txt")
                    )
                    agent_logs = "\n".join(
                        p.read_text(encoding="utf-8", errors="ignore")[-1500:]
                        for p in ora_out.rglob("stdout.txt")
                    )
                    feedback = (
                        f"Validation mismatch: nop={nop_val}, oracle={ora_val}.\n"
                        f"Agent stdout:\n{agent_logs}\nVerifier test-stdout:\n{verifier_logs}"
                    )
            except Exception as e:
                feedback = str(e)
                print(f"  [!] Exception: {e}")

if __name__ == "__main__":
    main()
