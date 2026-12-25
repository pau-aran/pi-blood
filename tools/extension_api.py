#!/usr/bin/env python3
"""Writes the source of packages/extension into packages/coding-agent/src/core/extensions/api_source.blood.

usage: tools/extension_api.py

pi_blood builds extensions against the very package it was made with, so it carries that package."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "packages/extension"
files = [PACKAGE / "package.blood", *sorted((PACKAGE / "src").glob("*.blood"))]
out = [
    "/// Made by tools/extension_api.py from packages/extension. Do not edit.",
    "namespace pi_blood.coding_agent.extensions",
    "",
    "priv fn api_files() -> Vec<SourceFile> {",
    "    [",
]
for file in files:
    text = file.read_text()
    assert '"##' not in text
    out.append(f'        SourceFile {{ path: "{file.relative_to(PACKAGE)}", text: r##"{text}"## }},')
out += ["    ]", "}", ""]
(ROOT / "packages/coding-agent/src/core/extensions/api_source.blood").write_text("\n".join(out))
