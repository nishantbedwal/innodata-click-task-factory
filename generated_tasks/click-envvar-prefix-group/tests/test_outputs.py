import click
from click.testing import CliRunner


def test_inherit_envvar_prefix_default():
    @click.group()
    @click.option('--foo', envvar='FOO')
    @click.pass_context
    def cli(ctx, foo):
        pass

    @cli.command()
    @click.option('--bar', envvar='CLI_BAR')
    @click.pass_context
    def sub(ctx, bar):
        click.echo(f"sub envvar prefix: {ctx.auto_envvar_prefix}")

    # By default, sub-context inherits auto_envvar_prefix if parent has one and info_name is present.
    # Wait, parent.auto_envvar_prefix is None unless set via context_settings or main. Let's test with auto_envvar_prefix set on group.

    @click.group(context_settings=dict(auto_envvar_prefix='MYAPP'))
    @click.pass_context
    def cli2(ctx):
        pass

    @cli2.command()
    @click.pass_context
    def sub2(ctx):
        click.echo(f"PREFIX:{ctx.auto_envvar_prefix}")

    runner = CliRunner()
    result = runner.invoke(cli2, ['sub2'])
    assert result.exit_code == 0
    assert "PREFIX:MYAPP_SUB2" in result.output


def test_inherit_envvar_prefix_disabled():
    @click.group(context_settings=dict(auto_envvar_prefix='MYAPP', inherit_envvar_prefix=False))
    @click.pass_context
    def cli(ctx):
        pass

    @cli.command()
    @click.pass_context
    def sub(ctx):
        click.echo(f"PREFIX:{ctx.auto_envvar_prefix}")

    runner = CliRunner()
    result = runner.invoke(cli, ['sub'])
    assert result.exit_code == 0
    assert "PREFIX:None" in result.output


def test_explicit_auto_envvar_prefix_overrides_inheritance():
    @click.group(context_settings=dict(auto_envvar_prefix='MYAPP'))
    @click.pass_context
    def cli(ctx):
        pass

    @cli.command(context_settings=dict(auto_envvar_prefix='CUSTOM'))
    @click.pass_context
    def sub(ctx):
        click.echo(f"PREFIX:{ctx.auto_envvar_prefix}")

    runner = CliRunner()
    result = runner.invoke(cli, ['sub'])
    assert result.exit_code == 0
    assert "PREFIX:CUSTOM" in result.output
