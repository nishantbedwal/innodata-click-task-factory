#!/bin/bash
set -euo pipefail
cd /app
cat << 'EOF' > /tmp/apply_patch.py
import pathlib

path = pathlib.Path('/app/src/click/types.py')
content = path.read_text('utf-8')

old_init_sig = '''    def __init__(
        self, choices: cabc.Iterable[_ValueT_co], case_sensitive: bool = True
    ) -> None:
        self.choices = tuple(choices)
        self.case_sensitive = case_sensitive'''

assert old_init_sig in content, 'Anchor not found'

new_init_sig = '''    normalize: str | t.Callable[[str], str] | None

    def __init__(
        self,
        choices: cabc.Iterable[_ValueT_co],
        case_sensitive: bool = True,
        normalize: str | t.Callable[[str], str] | None = None,
    ) -> None:
        self.choices = tuple(choices)
        self.case_sensitive = case_sensitive
        self.normalize = normalize'''

content = content.replace(old_init_sig, new_init_sig, 1)

old_norm_choice = '''    def normalize_choice(self, choice: object, ctx: Context | None) -> str:
        """
        Normalize a choice value, used to map a passed string to a choice.
        Each choice must have a unique normalized value.

        By default uses :meth:`Context.token_normalize_func` and if not case
        sensitive, convert it to a casefolded value.

        .. versionadded:: 8.2.0
        """
        normed_value = choice.name if isinstance(choice, enum.Enum) else str(choice)

        if ctx is not None and ctx.token_normalize_func is not None:
            normed_value = ctx.token_normalize_func(normed_value)

        if not self.case_sensitive:
            normed_value = normed_value.casefold()

        return normed_value'''

assert old_norm_choice in content, 'Anchor not found'

new_norm_choice = '''    def normalize_choice(self, choice: object, ctx: Context | None) -> str:
        """
        Normalize a choice value, used to map a passed string to a choice.
        Each choice must have a unique normalized value.

        By default uses :meth:`Context.token_normalize_func` and if not case
        sensitive, convert it to a casefolded value.

        .. versionadded:: 8.2.0
        """
        normed_value = choice.name if isinstance(choice, enum.Enum) else str(choice)

        if self.normalize == "lower":
            normed_value = normed_value.lower()
        elif self.normalize == "upper":
            normed_value = normed_value.upper()
        elif callable(self.normalize):
            normed_value = self.normalize(normed_value)
        else:
            if ctx is not None and ctx.token_normalize_func is not None:
                normed_value = ctx.token_normalize_func(normed_value)

            if not self.case_sensitive:
                normed_value = normed_value.casefold()

        return normed_value'''

content = content.replace(old_norm_choice, new_norm_choice, 1)
path.write_text(content, 'utf-8')

EOF
python3 /tmp/apply_patch.py
