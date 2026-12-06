#!/bin/bash
set -euo pipefail
cd /app
cat << 'EOF' > /tmp/apply_patch.py
import pathlib

def patch_click():
    core_path = pathlib.Path('/app/src/click/core.py')
    content = core_path.read_text('utf-8')

    # 1. Update Option.__init__ signature and body
    old_init_sig = '''    def __init__(
        self,
        param_decls: cabc.Sequence[str] | None = None,
        show_default: bool | str | None = None,
        prompt: bool | str = False,
        confirmation_prompt: bool | str = False,
        prompt_required: bool = True,
        hide_input: bool = False,
        is_flag: bool | None = None,
        flag_value: t.Any = UNSET,
        multiple: bool = False,
        count: bool = False,
        allow_from_autoenv: bool = True,
        type: types.ParamType[t.Any] | t.Any | None = None,
        help: str | None = None,
        hidden: bool = False,
        show_choices: bool = True,
        show_envvar: bool = False,
        deprecated: bool | str = False,
        **attrs: t.Any,
    ) -> None:
        super().__init__(
            param_decls,
            type=type,
            multiple=multiple,
            deprecated=deprecated,
            help=help,
            **attrs,
        )'''

    assert old_init_sig in content, 'Anchor old_init_sig not found'

    new_init_sig = '''    def __init__(
        self,
        param_decls: cabc.Sequence[str] | None = None,
        show_default: bool | str | None = None,
        prompt: bool | str = False,
        confirmation_prompt: bool | str = False,
        prompt_required: bool = True,
        hide_input: bool = False,
        is_flag: bool | None = None,
        flag_value: t.Any = UNSET,
        multiple: bool = False,
        count: bool = False,
        allow_from_autoenv: bool = True,
        type: types.ParamType[t.Any] | t.Any | None = None,
        help: str | None = None,
        hidden: bool = False,
        show_choices: bool = True,
        show_envvar: bool = False,
        envvar_delimiter: str | None = None,
        deprecated: bool | str = False,
        **attrs: t.Any,
    ) -> None:
        super().__init__(
            param_decls,
            type=type,
            multiple=multiple,
            deprecated=deprecated,
            help=help,
            **attrs,
        )
        self.envvar_delimiter = envvar_delimiter'''

    content = content.replace(old_init_sig, new_init_sig, 1)

    # 2. Update value_from_envvar to handle envvar_delimiter
    old_envvar_split = '''        # Split the envvar value if it is allowed to be repeated.
        value_depth = (self.nargs != 1) + bool(self.multiple)
        if value_depth > 0:
            multi_rv = self.type.split_envvar_value(rv)
            if self.multiple and self.nargs != 1:
                multi_rv = batch(multi_rv, self.nargs)  # type: ignore[assignment]

            return multi_rv'''

    assert old_envvar_split in content, 'Anchor old_envvar_split not found'

    new_envvar_split = '''        # Split the envvar value if it is allowed to be repeated.
        value_depth = (self.nargs != 1) + bool(self.multiple)
        if value_depth > 0:
            if self.envvar_delimiter is not None:
                multi_rv = rv.split(self.envvar_delimiter)
            else:
                multi_rv = self.type.split_envvar_value(rv)
            if self.multiple and self.nargs != 1:
                multi_rv = batch(multi_rv, self.nargs)  # type: ignore[assignment]

            return multi_rv'''

    content = content.replace(old_envvar_split, new_envvar_split, 1)

    core_path.write_text(content, 'utf-8')

if __name__ == '__main__':
    patch_click()

EOF
python3 /tmp/apply_patch.py
