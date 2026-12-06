# Task Instruction

Add support for a custom environment variable delimiter (`envvar_delimiter`) to `click.Option`.

## Specification
1. Modify `click.Option.__init__` to accept an optional parameter `envvar_delimiter: str | None = None`.
2. Store this as `self.envvar_delimiter = envvar_delimiter`. **Do NOT pass `envvar_delimiter` to `super().__init__`**.
3. In `Option.value_from_envvar` (or wherever environment variable values are split for `multiple` or `nargs != 1`), when `self.envvar_delimiter` is set and an envvar string is found, split the string using `rv.split(self.envvar_delimiter)` instead of the default whitespace-based splitting (`self.type.split_envvar_value(rv)` or similar).
4. Ensure existing options, tests, and behavior remain unaffected.
