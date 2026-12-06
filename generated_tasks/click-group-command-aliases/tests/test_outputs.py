import click
from click.testing import CliRunner


def test_command_aliases():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["l", "lst"])
    def list_cmd():
        click.echo("listed")

    runner = CliRunner()
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert result.output.strip() == "listed"

    result_alias = runner.invoke(cli, ["l"])
    assert result_alias.exit_code == 0
    assert result_alias.output.strip() == "listed"

    result_alias2 = runner.invoke(cli, ["lst"])
    assert result_alias2.exit_code == 0
    assert result_alias2.output.strip() == "listed"


def test_command_aliases_help():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["l"])
    def list_cmd():
        """List things."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "list (l)" in result.output
    assert "List things." in result.output
