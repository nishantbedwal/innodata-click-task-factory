Extend `click.Choice.__init__` in `src/click/types.py` to accept a `normalize` parameter:

`normalize: str | t.Callable[[str], str] | None = None`

### Requirements:
1. Support string values `'lower'` and `'upper'` (which should invoke `.lower()` and `.upper()` on the string representation during normalization), a custom callable taking a `str` and returning a `str`, or `None` (which falls back to the default normalization behavior, including context token normalization and case-sensitivity handling).
2. Store `self.normalize = normalize` and include it in `to_info_dict()` if applicable.
3. Integrate `normalize` into `normalize_choice(self, choice: object, ctx: Context | None) -> str`:
   - When `normalize` is `'lower'`, apply `.lower()`.
   - When `normalize` is `'upper'`, apply `.upper()`.
   - When `normalize` is a callable, call it with the string representation of the choice/value.
   - When `normalize` is `None`, use the existing default behavior (token normalization / casefold if not case sensitive).
4. Ensure that the original choices stored in `.choices` and displayed in error messages / help output remain unchanged and exact, while matching and accepting normalized inputs from the command line.
