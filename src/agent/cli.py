import click

from agent.commands.chat import chat
from agent.commands.start import start
from agent.env import load_app_environment


@click.group()
@click.version_option()
def cli() -> None:
    """Financial agent CLI."""
    load_app_environment()


cli.add_command(start)
cli.add_command(chat)
