# Task Instruction

Implement `inherit_envvar_prefix: bool = True` in `click.Context.__init__` and store it as `self.inherit_envvar_prefix = inherit_envvar_prefix`. When creating sub-contexts (in `Context.__init__` or `_make_sub_context`), if `parent is not None`, `auto_envvar_prefix is None`, `parent.auto_envvar_prefix is not None`, and `info_name is not None`, inherit `f'{parent.auto_envvar_prefix}_{info_name.upper()}'` only if `inherit_envvar_prefix` is `True` (otherwise keep `None`).

## Requirements
1. Update `click.Context.__init__` signature to accept `inherit_envvar_prefix: bool = True` (or handling `bool | None = None` if applicable, but default `True`). Store `self.inherit_envvar_prefix = inherit_envvar_prefix`.
2. Ensure sub-contexts created via `_make_sub_context` or `Context.__init__` respect `inherit_envvar_prefix` when determining `auto_envvar_prefix` from `parent.auto_envvar_prefix` and `info_name`.
3. Add comprehensive tests in `/tests/test_outputs.py` verifying both default behavior (`inherit_envvar_prefix=True`) and disabled behavior (`inherit_envvar_prefix=False`).
4. Ensure all existing tests in `tests/test_context.py` pass without modification.
