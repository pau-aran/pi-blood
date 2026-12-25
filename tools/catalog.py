#!/usr/bin/env python3
"""Writes packages/ai/src/catalog_data.blood from the model catalog of an installed Pi.

usage: tools/catalog.py <pi-ai package directory> <output file> <output file for image and decision models>

Only the facts are taken: which models a provider has, their limits, prices, levels and flags."""
import json, re, sys, os

# Pi's own service, and a protocol for decisions: not supported here.
SKIP = {"radius", "typesafe"}
# These say that the request comes from another program, which it does not.
OTHERS = {"User-Agent", "Editor-Version", "Editor-Plugin-Version", "Copilot-Integration-Id"}
LETTERS = [("off", "o"), ("minimal", "n"), ("low", "l"), ("medium", "m"), ("high", "h"), ("xhigh", "x"), ("max", "X")]

def number(n):
    return repr(n) if n % 1 else str(int(n))

def rates(c):
    out = [number(c[k]) for k in ("input", "output", "cacheRead", "cacheWrite")]
    while len(out) > 1 and out[-1] == "0": out.pop()
    return " ".join(out)

def levels(m):
    if not m["reasoning"]: return ""
    known = m.get("thinkingLevelMap") or {}
    out = []
    for name, letter in LETTERS:
        if name in known:
            if known[name] is None: continue
            # Only these APIs need to know that the model names a level as everyone does.
            plain = known[name] == name and name not in ("off", "minimal")
            out.append(letter + ("=" if m["api"].startswith(("bedrock", "mistral")) else "") if plain else f"{letter}={known[name]}")
        elif name not in ("xhigh", "max"): out.append(letter)
    return ",".join(out)

def flags(m):
    return json.dumps(m["compat"], separators=(",", ":")) if m.get("compat") else ""

def facts(m):
    """What only programs are told, or what is told as Pi writes it."""
    headers = {k: v for k, v in (m.get("headers") or {}).items() if k not in OTHERS}
    all = {"headers": headers, **{k: m.get(k) for k in ("thinkingLevelMap", "promptCache", "inputLimits")}}
    return json.dumps({"type": "chat", **{k: v for k, v in all.items() if v}}, separators=(",", ":"))

def main(package, target):
    data = os.path.join(package, "dist/providers/data")
    seen, known, out = [], [], []
    for provider in sorted(name[:-5] for name in os.listdir(data) if name.endswith(".json") and name[0] != "."):
        name = provider + ".json"
        if provider in SKIP: continue
        lines, place = [], None
        groups = json.load(open(os.path.join(data, name)))
        for group in (g for g in groups.values() if isinstance(g, dict)):
            for m in group.values():
                if m["type"] != "chat": continue
                here = f">{m['api']} {m['baseUrl']}" + "".join(f" {k}={v}" for k, v in (m.get("headers") or {}).items() if k not in OTHERS)
                if here != place: lines.append(here); place = here
                compat = flags(m)
                if compat and compat not in seen: seen.append(compat)
                about = facts(m)
                if about not in known: known.append(about)
                tiers = "/".join(f"{t['inputTokensAbove']} {rates(t)}" for t in m["cost"].get("tiers", []))
                fields = [m["id"], "" if m["name"] == m["id"] else m["name"], str(m["contextWindow"]), str(m["maxTokens"]), rates(m["cost"]), tiers,
                          "i" if "image" in m["input"] else "", levels(m), str(seen.index(compat) + 1) if compat else "", str(known.index(about) + 1)]
                assert not any("|" in f or "\n" in f or '"#' in f for f in fields), fields
                lines.append("|".join(fields))
        out.append((provider, lines))
    with open(target, "w") as f:
        f.write("/// Written by tools/catalog.py from the catalog of Pi 1.11.0: change that, not this.\n")
        f.write("namespace pi_blood.ai.provider\n\n")
        f.write("/// The flags of the models, which refer to them by number, from 1.\n")
        f.write(f"priv const FLAG_SETS: [str; {len(seen)}] = [\n")
        for s in seen: f.write(f'    r#"{s}"#,\n')
        f.write("]\n\n/// What programs are told of the models besides, by number too.\n")
        f.write(f"priv const FACT_SETS: [str; {len(known)}] = [\n")
        for s in known: f.write(f'    r#"{s}"#,\n')
        f.write("]\n\n/// The models of each provider. A line with `>` has the API, the address and the headers of those below it.\n")
        f.write("/// The others have the id, name, context window, longest reply, rates, rates for long prompts, `i` for\n/// images, thinking levels, flags and facts.\n")
        f.write(f"priv const MODEL_LINES: [(str, str); {len(out)}] = [\n")
        for provider, lines in out:
            f.write(f'    ("{provider}", r#"' + "\n".join(lines) + '"#),\n')
        f.write("]\n")

# TypeSafe has no chat models.
SKIP_SPECIAL = SKIP - {"typesafe"}

def special(package, target):
    """Image and decision models stay as JSON, as scripts get them."""
    data = os.path.join(package, "dist/providers/data")
    places = []
    for provider in sorted(name[:-5] for name in os.listdir(data) if name.endswith(".json") and name[0] != "."):
        if provider in SKIP_SPECIAL: continue
        for group in (g for g in json.load(open(os.path.join(data, provider + ".json"))).values() if isinstance(g, dict)):
            for m in group.values():
                if m["type"] == "chat": continue
                place = (provider, m["type"], m["api"], m["baseUrl"])
                if not places or places[-1][0] != place: places.append((place, []))
                places[-1][1].append(json.dumps({k: v for k, v in m.items() if k not in ("headers", "type", "provider", "api", "baseUrl")}, separators=(",", ":"), ensure_ascii=False))
    with open(target, "w") as f:
        f.write("/// Written by tools/catalog.py from the catalog of Pi 1.11.0: change that, not this.\nnamespace pi_blood.ai.special\n\n")
        f.write("/// The provider, type, API and address of some models, and their other fields: a line of JSON for each.\n")
        f.write(f"priv const MODELS: [(str, str, str, str, str); {len(places)}] = [\n")
        for (place, lines) in places:
            assert not any('"#' in line for line in lines)
            f.write("    (" + ", ".join(json.dumps(part) for part in place) + ', r#"' + "\n".join(lines) + '"#),\n')
        f.write("""]

/// The image and decision models of the catalog, as `models.json` would write them.
pub fn known_models() -> Vec<std.json.Value> {
    let models: Vec<std.json.Value> = []
    for (provider, kind, api, url, lines) in MODELS {
        let place = object([("type", .Str(kind.clone())), ("provider", .Str(provider.clone())), ("api", .Str(api.clone())), ("baseUrl", .Str(url.clone()))])
        for line in lines.split("\\n") { models.push(pi_blood.ai.provider.merged(place, std.json.Value.parse(line) ?? .Null)) }
    }
    models
}
""")

main(sys.argv[1], sys.argv[2])
special(sys.argv[1], sys.argv[3])
