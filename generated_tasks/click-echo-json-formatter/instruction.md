Implement `click.echo_json` in `src/click/termui.py` and export it in `src/click/__init__.py`.

### Specifications
1. **Function Signature (`src/click/termui.py`)**:
   ```python
   def echo_json(
       data: t.Any,
       indent: int | None = 2,
       sort_keys: bool = False,
       file: t.IO[t.AnyStr] | None = None,
       err: bool = False,
       color: bool | None = None,
   ) -> None:
   ```
   - Serializes `data` using Python's built-in `json.dumps(data, indent=indent, sort_keys=sort_keys)`.
   - Passes the resulting JSON string to `click.echo(..., file=file, err=err, color=color)`.

2. **Export (`src/click/__init__.py`)**:
   - Import and export `echo_json` from `.termui` so it is available directly under `click.echo_json`.

3. **Edge Cases & Behavior**:
   - Respects custom `indent` values (including `None` for compact JSON representation).
   - Respects `sort_keys=True` or `False`.
   - Forwards output streams (`file`), error streams (`err`), and color flags (`color`) directly to `click.echo`.
