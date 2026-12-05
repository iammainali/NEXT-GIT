"""Command line: python3 -m nextgit <command>"""
import sys

from . import objects, remote
from .repo import GitError, Repo

USAGE = """commands:
  init                  cat <hash>          add <path>...
  commit <message>      status              log
  diff                  branch [name]       switch <name>
  merge <branch>        clone <from> <to>   fetch
  pull                  push"""


def run(args):
    command, rest = (args[0], args[1:]) if args else ("help", [])
    need = {"cat": 1, "add": 1, "commit": 1, "switch": 1, "merge": 1, "clone": 2}
    known = "init cat add commit status log diff branch switch merge clone fetch pull push"
    if command not in known.split() or len(rest) < need.get(command, 0):
        print(USAGE)
        return 0 if command == "help" else 1
    if command == "init":
        print("created", Repo.init(".").gitdir)
        return 0
    if command == "clone":
        print("cloned into", remote.clone(rest[0], rest[1]).root)
        return 0

    repo = Repo.find()
    if command == "cat":
        kind, data = objects.read_object(repo.gitdir, rest[0])
        if kind == "tree":
            for path, (mode, oid) in objects.read_tree(repo.gitdir, rest[0]).items():
                print(mode, oid, path)
        else:
            print(data.decode(errors="replace"), end="")
    elif command == "add":
        repo.add(*rest)
    elif command == "commit":
        print(repo.commit(rest[0])[:7])
    elif command == "status":
        print("on branch", repo.current_branch())
        for label, paths in repo.status().items():
            for path in paths:
                print("  %-10s %s" % (label, path))
    elif command == "log":
        for oid in repo.ancestors(repo.head()):
            commit = objects.read_commit(repo.gitdir, oid)
            mark = " (merge)" if len(commit["parents"]) > 1 else ""
            print(oid[:7], commit["message"].split("\n")[0] + mark)
    elif command == "diff":
        print("\n".join(repo.diff()))
    elif command == "branch":
        if rest:
            repo.create_branch(rest[0])
        else:
            for name in repo.branches():
                print("*" if name == repo.current_branch() else " ", name)
    elif command == "switch":
        repo.switch(rest[0])
    elif command == "merge":
        print(repo.merge(rest[0]))
    elif command == "fetch":
        remote.fetch(repo)
    elif command == "pull":
        print(remote.pull(repo))
    elif command == "push":
        remote.push(repo)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1:]))
    except (GitError, ValueError, OSError) as error:
        print("error:", error, file=sys.stderr)
        sys.exit(1)
