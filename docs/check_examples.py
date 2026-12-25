#!/usr/bin/env python3
"""Compare the tables of the README and docs/ with the files of the repository."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPOSE = ("docker-compose.yml", "docker-compose.cuda.yml", "docker-compose.rocm.yml")


def services(name):
    body = (ROOT / name).read_text().split("\nservices:\n", 1)[1]
    parts = re.split(r"^  (\w+):\n", body, flags=re.M)[1:]
    out = {}
    for service, block in zip(parts[::2], parts[1::2]):
        image = re.search(r"image: (?:docker\.io/)?smartgic/([\w-]+):", block).group(1)
        context = re.search(r"(?:build|context): \./([\w-]+)", block)
        directory = context.group(1) if context else image.removeprefix("ovos-stt-server-")
        dockerfile = re.search(r"dockerfile: (\S+)", block)
        dockerfile = f"{directory}/{dockerfile.group(1) if dockerfile else 'Dockerfile'}"
        out[service] = {
            "image": image,
            "port": re.search(r'- "(\d+):8080"', block).group(1),
            "dockerfile": dockerfile,
            "engine": engine(dockerfile),
            "volumes": re.findall(r"- (ovos_\w+):/home/\$\{OVOS_USER\}/(\S+)", block),
        }
    return out


def engine(dockerfile):
    return re.search(r'--engine"?,? "?([\w-]+)', (ROOT / dockerfile).read_text()).group(1)


def rows(page, header):
    """Rows of the table that follows `header`; `page` may hold it under a given heading."""
    lines = (ROOT / page).read_text().splitlines()
    tables, current = [], None
    for line in lines:
        if line.startswith("|"):
            cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
            if current is None:
                current = [cells]
            elif not set(line) <= set("|-: "):
                current.append(cells)
        elif current:
            tables.append(current)
            current = None
    if current:
        tables.append(current)
    found = [t[1:] for t in tables if t[0] == header]
    if not found:
        sys.exit(f"{page}: no table with header {header}")
    return found


errors = []


def compare(label, documented, actual):
    print(f"{label}: {len(documented)} rows in the page, {len(actual)} in the sources")
    documented, actual = sorted(map(tuple, documented)), sorted(map(tuple, actual))
    for row in documented:
        if row not in actual:
            errors.append(f"{label}: page row not in sources: {row}")
    for row in actual:
        if row not in documented:
            errors.append(f"{label}: source row not in page: {row}")


stacks = {name: services(name) for name in COMPOSE}

tables = rows("docs/images.md", ["Service", "Image", "Host port", "Engine", "Dockerfile"])
if len(tables) != len(COMPOSE):
    sys.exit("docs/images.md: one service table for each compose file is necessary")
for name, table in zip(COMPOSE, tables):
    compare(f"images.md {name}", table,
            [(s, v["image"], v["port"], v["engine"], v["dockerfile"]) for s, v in stacks[name].items()])

compare("README.md ports",
        [r[:3] for r in rows("README.md", ["Service", "Host port", "STT engine",
                                           "Where the audio is transcribed"])[0]],
        [(s, v["port"], v["engine"]) for s, v in stacks[COMPOSE[0]].items()])

used = {v["dockerfile"] for stack in stacks.values() for v in stack.values()}
hardware = {"Dockerfile": "CPU", "Dockerfile.cuda": "NVIDIA CUDA", "Dockerfile.rocm": "AMD ROCm"}
dockerfiles = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("*/Dockerfile*")
                     if p.parent.name != "base")
compare("images.md without service", rows("docs/images.md", ["Dockerfile", "Engine", "Hardware"])[0],
        [(d, engine(d), hardware[d.split("/")[1]]) for d in dockerfiles if d not in used])

compare("run.md volumes", rows("docs/run.md", ["Compose file", "Service", "Volume", "Path"])[0],
        [(name, s, volume, path) for name, stack in stacks.items() for s, v in stack.items()
         for volume, path in v["volumes"] if path != "gradio_cached_examples"])

env = [line.split("=", 1) for line in (ROOT / ".env").read_text().split()]
compare("run.md .env", [r[:2] for r in rows("docs/run.md", ["Variable", "Value in the repository", "Use"])[0]],
        env)

confs = []
for path in ROOT.glob("*/*.conf"):
    stt = json.loads(path.read_text())["stt"]
    config = dict(stt[stt["module"]])
    model = config.pop("model", "not set")
    keys = ", ".join(f"`{k}`: `{json.dumps(v)}`" for k, v in config.items())
    confs.append((path.relative_to(ROOT).as_posix(), model, keys.strip("`")))
table = rows("docs/configuration.md", ["File", "Used by", "model", "Other keys"])[0]
compare("configuration.md", [(r[0], r[2], r[3]) for r in table], confs)


def used_by(conf):
    """The `Used by` cell of a conf file, from the Dockerfiles that copy it."""
    directory, name = conf.split("/")
    copies = f"COPY {name} /etc/mycroft/mycroft.conf"
    kinds = [kind.split()[-1] for dockerfile, kind in hardware.items()
             if (ROOT / directory / dockerfile).is_file()
             and copies in (ROOT / directory / dockerfile).read_text()]
    return f"{directory} {' and '.join(kinds)}"


compare("configuration.md Used by", [(r[0], r[1].replace("`", "")) for r in table],
        [(c[0], used_by(c[0])) for c in confs])

args, alpha_true = {}, []
for path in ROOT.glob("*/Dockerfile*"):
    name = path.relative_to(ROOT).as_posix()
    for key, value in re.findall(r"^ARG (\w+)=(\S+)$", path.read_text(), flags=re.M):
        if key == "ALPHA" and value == "true":
            alpha_true.append(name)
        else:
            args.setdefault(key, set()).add(value)
documented = rows("docs/build.md", ["Argument", "Default", "Effect"])[0]
compare("build.md arguments", [r[:2] for r in documented],
        [(k, "|".join(sorted(v))) for k, v in args.items()])

sentence = re.search(r"have `ALPHA=true` as the default: (.*)\.\n", (ROOT / "docs/build.md").read_text())
compare("build.md ALPHA=true", [(n,) for n in re.findall(r"`([^`]+)`", sentence.group(1))],
        [(n,) for n in alpha_true])

for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
