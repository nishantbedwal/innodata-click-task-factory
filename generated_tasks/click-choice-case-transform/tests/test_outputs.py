import click
from click.testing import CliRunner


def test_choice_normalize_lower():
    @click.command()
    @click.option("--val", type=click.Choice(["Foo", "Bar"], normalize="lower"))
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["--val", "foo"])
    assert result.exit_code == 0
    assert result.output.strip() == "Foo"


def test_choice_normalize_upper():
    @click.command()
    @click.option("--val", type=click.Choice(["foo", "bar"], normalize="upper"))
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["--val", "BAR"])
    assert result.exit_code == 0
    assert result.output.strip() == "bar"


def test_choice_normalize_callable():
    @click.command()
    @click.option("--val", type=click.Choice(["Foo", "Bar"], normalize=lambda s: s.upper()))
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["--val", "FOO"])
    assert result.exit_code == 0
    assert result.output.strip() == "Foo"


def test_choice_normalize_error_message():
    @click.command()
    @click.option("--val", type=click.Choice(["Foo", "Bar"], normalize="lower"))
    def cli(val):
        click.echo(val)

    runner = CliRunner()
    result = runner.invoke(cli, ["--val", "baz"])
    assert result.exit_code != 0
    assert "'baz' is not one of 'foo', 'bar'." in result.output
