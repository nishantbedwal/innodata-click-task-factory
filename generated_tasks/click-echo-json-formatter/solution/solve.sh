#!/bin/bash
set -euo pipefail
cd /app
cat << 'EOF' > /tmp/apply_patch.py
import pathlib

# 1. Modify src/click/termui.py
termui_path = pathlib.Path('/app/src/click/termui.py')
termui_content = termui_path.read_text('utf-8')

anchor = '''def secho(
    message: t.Any | None = None,
    file: t.IO[t.AnyStr] | None = None,
    nl: bool = True,
    err: bool = False,
    color: bool | None = None,
    **styles: t.Any,
) -> None:'''

assert anchor in termui_content, 'Anchor not found in termui.py'

echo_json_code = '''def echo_json(
    data: t.Any,
    indent: int | None = 2,
    sort_keys: bool = False,
    file: t.IO[t.AnyStr] | None = None,
    err: bool = False,
    color: bool | None = None,
) -> None:
    """Serialize a Python object to JSON and print it via :func:`echo`.

    .. versionadded:: 8.2.0

    :param data: The data to serialize.
    :param indent: The indentation to use. Defaults to 2. Set to None
                   for compact output.
    :param sort_keys: Whether to sort keys. Defaults to False.
    :param file: The file to write to. Defaults to stdout.
    :param err: Write to stderr instead of stdout.
    :param color: Control color formatting.
    """
    import json

    message = json.dumps(data, indent=indent, sort_keys=sort_keys)
    return echo(message, file=file, err=err, color=color)


def secho(
    message: t.Any | None = None,
    file: t.IO[t.AnyStr] | None = None,
    nl: bool = True,
    err: bool = False,
    color: bool | None = None,
    **styles: t.Any,
) -> None:'''

termui_content = termui_content.replace(anchor, echo_json_code, 1)
termui_path.write_text(termui_content, 'utf-8')

# 2. Modify src/click/__init__.py
init_path = pathlib.Path('/app/src/click/__init__.py')
init_content = init_path.read_text('utf-8')

init_anchor = 'from .termui import clear as clear'
assert init_anchor in init_content, 'Init anchor not found'

init_addition = 'from .termui import echo_json as echo_json\nfrom .termui import clear as clear'
init_content = init_content.replace(init_anchor, init_addition, 1)
init_path.write_text(init_content, 'utf-8')

EOF
python3 /tmp/apply_patch.py
