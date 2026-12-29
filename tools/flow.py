"""Install project-flow and keep the two upstream skill sets isolated. Python 3.10+."""
from pathlib import Path
import argparse, json, os, shutil, subprocess, tempfile, sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".dsh/skills/project-flow"
SOURCES = {
    "matt": ("https://github.com/mattpocock/skills.git", "skills",
             ("grill-with-docs", "to-spec", "to-tickets", "tdd", "implement", "code-review", "prototype",
              "grilling", "domain-modeling", "codebase-design")),
    "pstack": ("https://github.com/cursor/plugins.git", "pstack/skills",
               ("architect", "unslop", "create-verification-skill", "arena", "maintain-verification-skill")),
}


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True, stdout=subprocess.PIPE,
                          env={**os.environ, "GIT_TERMINAL_PROMPT":"0"}, timeout=240).stdout.strip()


def safe(path):
    if path.is_symlink() or getattr(path, "is_junction", lambda:False)():
        raise ValueError(f"Link refused: {path}")


def install(project, src=SKILL):
    if not project.is_dir():
        raise ValueError(f"Missing project: {project}")
    root = project.resolve()
    dest = root / ".dsh/skills/project-flow"
    for p in [dest.parent.parent, dest.parent, dest]:
        safe(p)
    if not (src / "SKILL.md").is_file():
        raise ValueError("Missing SKILL.md")
    def tree(base):
        data = {}
        for p in base.rglob("*"):
            safe(p)
            if p.is_file():
                data[p.relative_to(base)] = p.read_bytes()
        return data
    expected = tree(src)
    if dest.exists():
        if tree(dest) != expected:
            raise ValueError(f"Local changes or another version at {dest}; compare before updating.")
        return "unchanged"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        pending = Path(tmp) / "project-flow"
        shutil.copytree(src, pending)
        if tree(pending) != expected:
            raise ValueError("Copy verification failed")
        pending.rename(dest)
    return "installed"


def prepare(key, source, cache):
    url, rel, names = source
    safe(cache)
    cache.mkdir(parents=True, exist_ok=True)
    dest = cache / key
    safe(dest)
    if dest.exists():
        verify(dest, source)
        return "verified"
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        out = Path(tmp) / "workspace"
        repo = out / "source"
        if Path(url).is_dir():
            # Offline checkout, including its git metadata. No shell helper needed.
            shutil.copytree(url, repo, symlinks=True)
        else:
            git("clone", "--depth", "1", "--no-tags", "--", url, str(repo))
        rev = git("rev-parse", "HEAD", cwd=repo)
        if not any((p / "LICENSE").is_file() or (p / "LICENSE.md").is_file()
                   for p in (repo, (repo / rel).parent)):
            raise ValueError("Check upstream licensing before installing")
        # Keep the entire upstream tree for sibling skill references. No install hooks.
        catalog = out / ".dsh/skills"
        paths = {}
        for name in names:
            found = list((repo / rel).rglob(name + "/SKILL.md"))
            if len(found) != 1:
                raise ValueError(f"Check changed upstream layout: {name}")
            folder = found[0].parent
            if not folder.resolve().is_relative_to(repo.resolve()):
                raise ValueError("Skill outside repository")
            paths[name] = folder.relative_to(repo).as_posix()
            for item in [folder, *folder.rglob("*")]:
                safe(item)
            shutil.copytree(folder, catalog / name)
        meta = dict(url=url, revision=rev, skills=paths)
        (out / "source-lock.json").write_text(json.dumps(meta, indent=2)+"\n", encoding="utf8")
        verify(out, source)
        out.rename(dest)
    return rev


def verify(base, source):
    url, _, names = source
    meta = json.loads((base / "source-lock.json").read_text(encoding="utf8"))
    repo = base / "source"
    if meta['url'] != url or meta['revision'] != git("rev-parse","HEAD",cwd=repo):
        raise ValueError("Unexpected source or commit")
    if git("status","--porcelain",cwd=repo):
        raise ValueError("Changed upstream checkout")
    for name in names:
        raw = repo / meta["skills"][name]
        copy = base / ".dsh/skills" / name
        if not raw.resolve().is_relative_to(repo.resolve()) or not (raw/"SKILL.md").is_file():
            raise ValueError(name)
        def snapshot(d):
            return {p.relative_to(d):p.read_bytes() for p in d.rglob("*") if p.is_file()}
        if snapshot(raw) != snapshot(copy):
            raise ValueError(f"Modified installation: {name}")


def main():
    parser = argparse.ArgumentParser()
    cmds = parser.add_subparsers(dest="action", required=True)
    cmds.add_parser("install").add_argument("projects", type=Path, nargs="+")
    cmds.add_parser("upstream").add_argument("source", choices=["all",*SOURCES], default="all", nargs="?")
    opts = parser.parse_args()
    errors = 0
    jobs = opts.projects if opts.action == "install" else (list(SOURCES) if opts.source=="all" else [opts.source])
    for job in jobs:
        try:
            if opts.action == "install":
                result = install(job)
            else:
                result = prepare(job, SOURCES[job], ROOT/".local")
            print(job, result)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as err:
            print(job, err, file=sys.stderr)
            errors += 1
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
