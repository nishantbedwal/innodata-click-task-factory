#!/bin/bash
set -euo pipefail
cd /app
cat << 'EOF' > /tmp/apply_patch.py
import pathlib

path = pathlib.Path("/app/src/click/core.py")
content = path.read_text("utf-8")

old_ctx_sig = """        show_default: bool | None = None,
    ) -> None:"""
assert old_ctx_sig in content, "Context.__init__ sig not found"
content = content.replace(old_ctx_sig, """        show_default: bool | None = None,
        inherit_envvar_prefix: bool = True,
    ) -> None:""", 1)

old_ctx_end = """        self.show_default = show_default"""
assert old_ctx_end in content, "self.show_default not found"
content = content.replace(old_ctx_end, """        self.show_default = show_default
        self.inherit_envvar_prefix = inherit_envvar_prefix
        parent_allows = getattr(parent, "inherit_envvar_prefix", True) if parent is not None else True
        if not (inherit_envvar_prefix and parent_allows) and auto_envvar_prefix is None:
            self.auto_envvar_prefix = None""", 1)

old_mk_ctx = """        ctx = self.context_class(self, info_name=info_name, parent=parent, **extra)"""
assert old_mk_ctx in content, "make_context call not found"
content = content.replace(old_mk_ctx, """        ctx = self.context_class(self, info_name=info_name, parent=parent, **extra)
        if (
            parent is not None
            and not getattr(parent, "inherit_envvar_prefix", True)
            and extra.get("auto_envvar_prefix") is None
        ):
            ctx.auto_envvar_prefix = None""", 1)

path.write_text(content, "utf-8")

EOF
python3 /tmp/apply_patch.py
