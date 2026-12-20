#!/usr/bin/env python3
"""
autosync.py — watches a git folder, and when files change it:
  1. commits everything (the commit message is the newest line of CHANGELOG.md when that file changed,
     e.g. "(ALPHA v0.10.0 | 20/12/26) Added changelog"; otherwise "Update <file names>")
  2. pushes to GitHub
CHANGELOG.md itself is written by Claude in the "(ALPHA vX.Y.Z | dd/mm/yy) text" format. Add --auto-changelog
if you want this script to write generic entries by itself instead.

Works with a repo you also use in GitHub Desktop (the commits just show up there).
Only needs Python 3 and git. No packages to install.

  python autosync.py                 # watch the current folder
  python autosync.py "C:\\path\\to\\repo"
  python autosync.py --once          # sync once and exit
  python autosync.py --quiet 30      # wait 30s of no edits before committing (default 15)

Optional: write a message into a file called  .changenote  to override the commit message once (it is deleted after).
Stop with Ctrl+C.
"""
import argparse, os, subprocess, sys, time, datetime

IGNORE_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
SKIP_IN_LIST = {"CHANGELOG.md", ".changenote"}
CHANGELOG = "CHANGELOG.md"
NOTE = ".changenote"
HEADER = "# Changelog\n\nAutomatically generated. Newest changes first.\n"


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{r.stdout}\n{r.stderr}".strip())
    return r


def changed_files(repo):
    out = git(repo, "status", "--porcelain", "-z", "--untracked-files=all").stdout
    files = []
    parts = out.split("\0")
    i = 0
    while i < len(parts):
        p = parts[i]
        i += 1
        if len(p) < 4:
            continue
        status, path = p[:2], p[3:]
        if status[0] in "RC":          # renames list the old name next
            i += 1
        files.append(path)
    return [f for f in files if os.path.basename(f) not in IGNORE_NAMES]


def fingerprint(repo, files):
    sig = []
    for f in files:
        try:
            st = os.stat(os.path.join(repo, f))
            sig.append((f, st.st_mtime_ns, st.st_size))
        except OSError:
            sig.append((f, 0, 0))        # deleted
    return tuple(sorted(sig))


def make_message(repo, files):
    note_path = os.path.join(repo, NOTE)
    note = ""
    if os.path.exists(note_path):
        with open(note_path, encoding="utf-8", errors="replace") as fh:
            note = fh.read().strip()
    names = [os.path.basename(f) for f in files if os.path.basename(f) not in SKIP_IN_LIST]
    if note:
        return note, names
    if any(os.path.basename(f) == CHANGELOG for f in files):
        try:
            with open(os.path.join(repo, CHANGELOG), encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("(") and "v" in line[:20]:
                        return line.strip(), names
        except OSError:
            pass
    if not names:
        return "Update changelog", names
    shown = ", ".join(names[:5]) + (f" +{len(names) - 5} more" if len(names) > 5 else "")
    return f"Update {shown}", names


def write_changelog(repo, message, names):
    path = os.path.join(repo, CHANGELOG)
    body = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            old = fh.read()
        body = old[len(HEADER):] if old.startswith(HEADER) else old.replace("# Changelog", "", 1)
        body = body.lstrip("\n")
    now = datetime.datetime.now()
    day, hm = now.strftime("%Y-%m-%d"), now.strftime("%H:%M")
    lines = message.strip().splitlines()
    entry = f"- **{hm}** \u2014 {lines[0]}\n" + "".join(f"  {l}\n" for l in lines[1:] if l.strip())
    if names and not lines[0].startswith("Update "):      # custom note: also list the files
        entry += f"  _files: {', '.join(names[:12])}{' ...' if len(names) > 12 else ''}_\n"
    heading = f"## {day}\n"
    if body.startswith(heading):
        body = heading + entry + body[len(heading):]
    else:
        body = heading + entry + "\n" + body
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HEADER + "\n" + body.rstrip("\n") + "\n")


def push(repo):
    r = git(repo, "push", check=False)
    if r.returncode == 0:
        return True
    if "no upstream" in r.stderr or "has no upstream" in r.stderr:
        branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        r = git(repo, "push", "-u", "origin", branch, check=False)
        if r.returncode == 0:
            return True
    if "rejected" in r.stderr or "non-fast-forward" in r.stderr or "fetch first" in r.stderr:
        print("  remote has newer commits — pulling (rebase) and retrying")
        p = git(repo, "pull", "--rebase", "--autostash", check=False)
        if p.returncode != 0:
            git(repo, "rebase", "--abort", check=False)
            print("  !! couldn't merge automatically. Open GitHub Desktop and resolve it, then I'll carry on.\n" + p.stderr.strip())
            return False
        r = git(repo, "push", check=False)
        if r.returncode == 0:
            return True
    print("  !! push failed (will retry next change):\n  " + (r.stderr.strip() or r.stdout.strip()).replace("\n", "\n  "))
    return False


AUTO_CHANGELOG = False


def sync(repo, files):
    message, names = make_message(repo, files)
    note_path = os.path.join(repo, NOTE)
    if AUTO_CHANGELOG:
        write_changelog(repo, message, names)
    if os.path.exists(note_path):
        os.remove(note_path)
    git(repo, "add", "-A")
    if git(repo, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return
    first = message.strip().splitlines()[0]
    git(repo, "commit", "-m", first, *sum([["-m", l] for l in message.strip().splitlines()[1:] if l.strip()], []))
    print(f"[{time.strftime('%H:%M:%S')}] committed: {first}")
    if push(repo):
        print(f"[{time.strftime('%H:%M:%S')}] uploaded to GitHub")


def main():
    ap = argparse.ArgumentParser(description="Auto-commit, update CHANGELOG.md and push.")
    ap.add_argument("repo", nargs="?", default=".")
    ap.add_argument("--quiet", type=int, default=15, help="seconds with no edits before committing")
    ap.add_argument("--interval", type=int, default=3, help="how often to check for changes")
    ap.add_argument("--auto-changelog", action="store_true", help="write generic CHANGELOG.md entries automatically")
    ap.add_argument("--once", action="store_true", help="sync once and exit")
    a = ap.parse_args()
    global AUTO_CHANGELOG
    AUTO_CHANGELOG = a.auto_changelog
    repo = os.path.abspath(a.repo)
    try:
        top = git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    except Exception as e:
        sys.exit(f"{repo} is not a git repository (or git isn't installed).\n{e}")
    repo = top
    print(f"Watching {repo}\nEdit files as usual — they are committed + pushed {a.quiet}s after you stop editing. Ctrl+C to stop.")
    last, since = None, 0
    while True:
        try:
            files = changed_files(repo)
            if not files:
                last = None
            else:
                fp = fingerprint(repo, files)
                if fp != last:
                    last, since = fp, time.time()
                elif a.once or time.time() - since >= a.quiet:
                    sync(repo, files)
                    last = None
            if a.once and last is None:
                return
        except KeyboardInterrupt:
            print("\nstopped.")
            return
        except Exception as e:
            print("!!", e)
        try:
            time.sleep(0 if a.once and last is not None else a.interval)
        except KeyboardInterrupt:
            print("\nstopped.")
            return


if __name__ == "__main__":
    main()
