"""Build the command and Python references without opening a connection."""
import ast
import inspect
import json
import textwrap
from pathlib import Path

import aunis
from aunis import Aunis
from aunis import aunis as api
from aunis.core.registry import COMMANDS


def heading(title, char):
    return f"{title}\n{char * len(title)}\n\n"


def methods(client):
    for prefix, obj in [("", client), *vars(client).items()]:
        if type(obj).__module__ != api.__name__:
            continue
        for name, method in inspect.getmembers(type(obj), inspect.isfunction):
            if name.startswith("_"):
                continue
            method = getattr(obj, name)
            tree = ast.parse(textwrap.dedent(inspect.getsource(method)))
            for call in ast.walk(tree):
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                        and call.func.attr in {"call", "_call", "_value"}
                        and call.args and isinstance(call.args[0], ast.Constant)):
                    yield call.args[0].value, (prefix + "." if prefix else "") + name, method


def generate(app):
    root = Path(app.srcdir)
    out = root / "_generated"
    out.mkdir(exist_ok=True)
    client = Aunis()
    wrappers = {k: (path, method) for k, path, method in methods(client)}
    entries = json.loads((root / "commands.json").read_text(encoding="utf-8"))
    if set(entries) != set(COMMANDS) or set(wrappers) != set(COMMANDS):
        raise ValueError(f"Check manual entries {entries.keys() ^ COMMANDS.keys()} "
                         f"and wrappers {wrappers.keys() ^ COMMANDS.keys()}")
    sections = {}
    for key, (group, syntax, description, example) in entries.items():
        spec = COMMANDS[key]
        path, method = wrappers[key]
        args = [a for a in spec.arguments if a.user]
        if len(inspect.signature(method).parameters) != len(args):
            raise ValueError(key)
        if client.parse_script(example)[0].name != key or syntax.split()[0] != key:
            raise ValueError(example)
        values = ", ".join(example.split()[1:])
        signature = ", ".join({"Z-Controller setpoint": "Current setpoint (A)", "Amplitude": "Amplitude (V)"}.get(a.name, a.name) + " (" + a.converter.__name__ + ")" for a in args)
        detail = " ".join(description.splitlines())
        sections.setdefault(group, []).append(
            heading(syntax, "^") + detail + "\n\n"
            + (f"Arguments: {signature}\n\n" if args else "")
            + f"Script: ``{example}``\n\nPython: ``aunis.{path}({values})``\n\n")
    commands = "".join(heading(group, "~") + "".join(items) for group, items in sections.items())
    save(out / "commands.inc", commands)
    if app.tags.has("manual"):
        return
    reference = heading("Client", "-") + ".. autoclass:: aunis.Aunis\n   :members:\n\n"
    for name in api.__all__:
        cls = getattr(api, name)
        if cls is Aunis:
            continue
        attr = next(k for k, v in vars(client).items() if isinstance(v, cls))
        reference += heading("aunis." + attr, "-")
        reference += f".. autoclass:: aunis.aunis.{name}\n   :members:\n\n"
    for title, errors in [("Commands and results", False), ("Exceptions", True)]:
        reference += heading(title, "-")
        for name in aunis.__all__:
            cls = getattr(aunis, name)
            if cls is Aunis or issubclass(cls, Exception) != errors:
                continue
            reference += f".. autoclass:: aunis.{name}\n   :members:\n\n"
    save(out / "api.inc", reference)


def save(path, text):
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def manual_sources(app, name, source):
    """Remove online-only links before Sphinx resolves the manual tree."""
    if app.tags.has("manual"):
        import re
        source[0] = re.sub(r"(?m)^\.\. only:: not manual\n(?:[ \t]+.*\n|\n)*", "", source[0])


def setup(app):
    app.connect("source-read", manual_sources)
    app.connect("builder-inited", generate)
    return {"parallel_read_safe": True}

