import json
import pytest
from click.testing import CliRunner
import click


def test_echo_json_basic():
    runner = CliRunner()

    @click.command()
    def cli():
        click.echo_json({"hello": "world", "b": 2, "a": 1})

    result = runner.invoke(cli)
    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert parsed == {"hello": "world", "b": 2, "a": 1}
    # Default indent is 2
    assert "\n" in result.output


def test_echo_json_sort_keys():
    runner = CliRunner()

    @click.command()
    def cli():
        click.echo_json({"b": 2, "a": 1}, sort_keys=True, indent=None)

    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert result.output.strip() == '{"a": 1, "b": 2}'


def test_echo_json_err():
    runner = CliRunner()

    @click.command()
    def cli():
        click.echo_json({"status": "error"}, err=True)

    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert result.stdout == ""
    assert '"status": "error"' in result.stderr
    assert "status" in result.stderr


def test_echo_json_custom_indent():
    runner = CliRunner()

    @click.command()
    def cli():
        click.echo_json([1, 2, 3], indent=4)

    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert "    " in result.output
