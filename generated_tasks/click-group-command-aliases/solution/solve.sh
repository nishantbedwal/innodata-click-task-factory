#!/bin/bash
set -euo pipefail
cd /app
cat << 'EOF' > /tmp/apply_patch.py
import pathlib

path = pathlib.Path("/app/src/click/core.py")
content = path.read_text("utf-8")

old_cmd_init = """        deprecated: bool | str = False,
    ) -> None:"""
assert old_cmd_init in content, "Command.__init__ sig not found"
content = content.replace(old_cmd_init, """        deprecated: bool | str = False,
        aliases: cabc.Sequence[str] | None = None,
    ) -> None:""", 1)

old_cmd_attr = """        self.hidden = hidden
        self.deprecated = deprecated"""
assert old_cmd_attr in content, "self.deprecated not found"
content = content.replace(old_cmd_attr, """        self.hidden = hidden
        self.deprecated = deprecated
        self.aliases: list[str] = list(aliases) if aliases else []""", 1)

old_grp_init = """        #: The registered subcommands by their exported names.
        self.commands = commands"""
assert old_grp_init in content, "self.commands not found"
content = content.replace(old_grp_init, """        #: The registered subcommands by their exported names.
        self.commands = commands
        self._aliases: dict[str, str] = {}
        for cmd_name, cmd_obj in list(self.commands.items()):
            for alias in getattr(cmd_obj, "aliases", ()):
                self._aliases[alias] = cmd_name""", 1)

old_add = """        self.commands[name] = cmd"""
assert old_add in content, "add_command assignment not found"
content = content.replace(old_add, """        self.commands[name] = cmd
        for alias in getattr(cmd, "aliases", ()):
            self._aliases[alias] = name""", 1)

old_get = """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:"""
assert old_get in content, "get_command header not found"
content = content.replace(old_get, """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        if cmd_name not in self.commands and cmd_name in self._aliases:
            cmd_name = self._aliases[cmd_name]""", 1)

old_fmt = """            commands.append((subcommand, cmd))"""
assert old_fmt in content, "format_commands append not found"
content = content.replace(old_fmt, """            aliases = getattr(cmd, "aliases", None)
            label = f"{subcommand} ({', '.join(aliases)})" if aliases else subcommand
            commands.append((label, cmd))""", 1)

path.write_text(content, "utf-8")

EOF
python3 /tmp/apply_patch.py
