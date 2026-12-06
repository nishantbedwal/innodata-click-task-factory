import os
import click
from click.testing import CliRunner

def test_option_envvar_delimiter_multiple(monkeypatch):
    monkeypatch.setenv("FOO_LIST", "a,b,c")

    @click.command()
    @click.option("--foo", multiple=True, envvar="FOO_LIST", envvar_delimiter=",")
    def cli(foo):
        click.echo("-".join(foo))

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert result.output.strip() == "a-b-c"

def test_option_envvar_delimiter_nargs(monkeypatch):
    monkeypatch.setenv("FOO_PAIR", "val1:val2")

    @click.command()
    @click.option("--foo", nargs=2, envvar="FOO_PAIR", envvar_delimiter=":")
    def cli(foo):
        click.echo(f"{foo[0]}-{foo[1]}")

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert result.output.strip() == "val1-val2"

def test_option_envvar_delimiter_spaces_preserved(monkeypatch):
    monkeypatch.setenv("FOO_LIST", "hello world,foo bar")

    @click.command()
    @click.option("--foo", multiple=True, envvar="FOO_LIST", envvar_delimiter=",")
    def cli(foo):
        for item in foo:
            click.echo(f"[{item}]")

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert "[hello world]" in result.output
    assert "[foo bar]" in result.output
