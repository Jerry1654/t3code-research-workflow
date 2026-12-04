#!/usr/bin/env python3
"""Check and render the prompt templates in this repository.

  python3 scripts/t3rules.py check
  python3 scripts/t3rules.py render --lang zh --env local.env --out build
  python3 scripts/t3rules.py diff-lead --lang zh --env local.env

Standard library only.
"""
from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"
LANGS = ("zh", "en")
PLACEHOLDERS = ("WORKER_HOST", "WORKER_HOME", "LEAD_IP")

# repo path (inside prompts/<lang>/) -> (machine, install path relative to that machine's home)
LAYOUT = {
    "entry/CLAUDE.md": ("lead", ".claude/CLAUDE.md"),
    "LEAD.md": ("lead", ".t3/rules/LEAD.md"),
    "CARBON.md": ("lead", ".t3/rules/CARBON.md"),
    "lead-workflow.md": ("lead", ".t3/lead-workflow.md"),
    "entry/AGENTS.md": ("worker", ".codex/AGENTS.md"),
    "entry/GEMINI.md": ("worker", ".gemini/GEMINI.md"),
    "GPT.md": ("worker", ".t3/rules/GPT.md"),
}
# CARBON.md is installed on both machines.
EXTRA_WORKER = {"CARBON.md": ".t3/rules/CARBON.md"}

# Things that must never reach a public commit. Each entry: (name, regex, how to fix).
PRIVACY = (
    ("private IPv4 address", r"\b(?:10|127|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(?:\.\d{1,3})?\b",
     "replace it with {{LEAD_IP}} or an example such as 203.0.113.10"),
    ("Windows user directory", r"[A-Za-z]:\\Users\\(?!<)[^\\\s`]+",
     "replace it with {{WORKER_HOME}}"),
    ("Linux home directory", r"/home/(?!<)[A-Za-z0-9_.-]+",
     "use ~ instead"),
    ("Windows default host name", r"\bDESKTOP-[A-Z0-9]{5,}\b",
     "replace it with {{WORKER_HOST}}"),
    ("e-mail address", r"\b[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|example\.)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
     "remove it"),
    ("secret-looking token", r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,})\b",
     "remove it and rotate the token"),
)


def tracked_text_files() -> list[Path]:
    """Files git would publish (tracked + untracked-but-not-ignored)."""
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "-z"],
        cwd=ROOT, capture_output=True, check=True,
    ).stdout.decode()
    return [ROOT / p for p in out.split("\0") if p and (ROOT / p).is_file()]


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip()
    missing = [k for k in PLACEHOLDERS if not values.get(k)]
    if missing:
        sys.exit(f"{path}: missing {', '.join(missing)}. Copy config.example.env and fill in every key.")
    return values


def structure(text: str) -> dict:
    """What a translation must keep identical to the source."""
    sections: list[int] = []
    for line in text.splitlines():
        if line.startswith("#"):
            sections.append(0)
        elif line.startswith("- ") and sections:
            sections[-1] += 1
    spans = re.findall(r"`([^`\n]+)`", text)
    return {
        "bullets per heading": sections,
        "table rows": sum(1 for line in text.splitlines() if line.startswith("|")),
        "ASCII code spans": sorted(s for s in spans if s.isascii()),
        "placeholders": sorted(re.findall(r"\{\{(\w+)\}\}", text)),
    }


def check() -> int:
    errors: list[str] = []

    # 1. Privacy: nothing machine-specific or secret in publishable files.
    this_file = Path(__file__).resolve()
    for path in tracked_text_files():
        if path.resolve() == this_file:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"{path.relative_to(ROOT)}: not UTF-8. Re-save it as UTF-8.")
            continue
        if "\r\n" in text:
            errors.append(f"{path.relative_to(ROOT)}: CRLF line endings. Convert to LF.")
        for number, line in enumerate(text.splitlines(), 1):
            for name, pattern, fix in PRIVACY:
                found = re.search(pattern, line)
                if found:
                    errors.append(f"{path.relative_to(ROOT)}:{number}: {name} `{found.group(0)}`; {fix}.")

    # 2. Same files and only known placeholders in every language.
    for lang in LANGS:
        present = {p.relative_to(PROMPTS / lang).as_posix() for p in (PROMPTS / lang).rglob("*.md")}
        for name in sorted(set(LAYOUT) - present):
            errors.append(f"prompts/{lang}/{name}: missing. Every language carries every file in LAYOUT.")
        for name in sorted(present - set(LAYOUT)):
            errors.append(f"prompts/{lang}/{name}: not in LAYOUT. Add it to LAYOUT in scripts/t3rules.py or delete it.")
        for name in sorted(present):
            text = (PROMPTS / lang / name).read_text(encoding="utf-8")
            for key in sorted(set(re.findall(r"\{\{(\w+)\}\}", text)) - set(PLACEHOLDERS)):
                errors.append(f"prompts/{lang}/{name}: unknown placeholder {{{{{key}}}}}. Known: {', '.join(PLACEHOLDERS)}.")

    # 3. Translation parity: zh is the source, the others must keep its structure.
    source = LANGS[0]
    for lang in LANGS[1:]:
        for name in LAYOUT:
            a, b = PROMPTS / source / name, PROMPTS / lang / name
            if not (a.exists() and b.exists()):
                continue
            sa, sb = structure(a.read_text(encoding="utf-8")), structure(b.read_text(encoding="utf-8"))
            for key in sa:
                if sa[key] != sb[key]:
                    detail = ""
                    if isinstance(sa[key], list) and sa[key] and isinstance(sa[key][0], str):
                        only_a = [x for x in sa[key] if x not in sb[key]]
                        only_b = [x for x in sb[key] if x not in sa[key]]
                        detail = f" only in {source}: {only_a}; only in {lang}: {only_b}"
                    else:
                        detail = f" {source}: {sa[key]}; {lang}: {sb[key]}"
                    errors.append(
                        f"prompts/{lang}/{name}: {key} differ from prompts/{source}/{name}.{detail}. "
                        f"Apply the same edit to both languages."
                    )

    # 4. READMEs: every language file links to all the others and has the same headings count.
    readmes = sorted(ROOT.glob("README*.md"))
    counts = {}
    for path in readmes:
        text = path.read_text(encoding="utf-8")
        counts[path.name] = sum(1 for line in text.splitlines() if line.startswith("## "))
        for other in readmes:
            if other != path and f"({other.name})" not in text:
                errors.append(f"{path.name}: no link to {other.name}. Add it to the language bar at the top.")
        for linked in re.findall(r"\((README[\w.-]*\.md)\)", text):
            if not (ROOT / linked).exists():
                errors.append(f"{path.name}: links to {linked}, which does not exist. Add the file or remove the link.")
        for asset in re.findall(r'"(assets/[^"]+)"', text):
            if not (ROOT / asset).exists():
                errors.append(f"{path.name}: refers to {asset}, which does not exist. Run python3 scripts/make_figures.py.")

    # 5. Figures in assets/ are exactly what scripts/make_figures.py generates.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import make_figures
    for name, content in make_figures.figures().items():
        target = ROOT / "assets" / name
        if not target.exists() or target.read_text(encoding="utf-8") != content:
            errors.append(f"assets/{name}: out of date. Run python3 scripts/make_figures.py and commit the result.")

    if len(set(counts.values())) > 1:
        errors.append(f"README files have different numbers of `## ` sections: {counts}. Apply the same edit to every language.")

    for line in errors:
        print("FAIL", line)
    print(f"{len(errors)} problem(s)." if errors else "All checks passed.")
    return 1 if errors else 0


def rendered(lang: str, env: dict[str, str]) -> dict[tuple[str, str], str]:
    files: dict[tuple[str, str], str] = {}
    for name, (machine, dest) in LAYOUT.items():
        text = (PROMPTS / lang / name).read_text(encoding="utf-8")
        for key in PLACEHOLDERS:
            text = text.replace("{{" + key + "}}", env[key])
        files[(machine, dest)] = text
        if name in EXTRA_WORKER:
            files[("worker", EXTRA_WORKER[name])] = text
    return files


def render(lang: str, env_path: Path, out: Path) -> int:
    for (machine, dest), text in rendered(lang, read_env(env_path)).items():
        target = out / machine / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        print(target.relative_to(out.parent) if out.parent in target.parents else target)
    return 0


def diff_lead(lang: str, env_path: Path) -> int:
    """Compare the rendered lead-side files with what is installed in this home directory."""
    changed = 0
    for (machine, dest), text in rendered(lang, read_env(env_path)).items():
        if machine != "lead":
            continue
        live = Path.home() / dest
        current = live.read_text(encoding="utf-8") if live.exists() else ""
        if current != text:
            changed += 1
            sys.stdout.writelines(difflib.unified_diff(
                current.splitlines(True), text.splitlines(True), f"installed ~/{dest}", f"rendered {dest}"))
    print(f"{changed} lead-side file(s) differ from the installed copy." if changed else "Installed lead-side files match the repository.")
    return 1 if changed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="privacy scan, placeholder check, translation parity")
    for name, text in (("render", "fill placeholders and write files in install layout"),
                       ("diff-lead", "diff rendered lead-side files against this home directory")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--lang", choices=LANGS, default="zh")
        p.add_argument("--env", type=Path, default=ROOT / "local.env")
        if name == "render":
            p.add_argument("--out", type=Path, default=ROOT / "build")
    args = parser.parse_args()
    if args.command == "check":
        return check()
    if args.command == "render":
        return render(args.lang, args.env, args.out)
    return diff_lead(args.lang, args.env)


if __name__ == "__main__":
    sys.exit(main())
