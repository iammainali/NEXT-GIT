"""Sharing work. A remote is simply another full repository in another folder."""
import os

from . import objects
from .repo import GitError, Repo


def copy_history(source, target, tip):
    """Copy every object reachable from tip that target does not have yet."""
    todo = [tip]
    seen = set()
    while todo:
        oid = todo.pop()
        if oid in seen:
            continue
        seen.add(oid)
        kind, data = objects.read_object(source.gitdir, oid)
        if kind == "commit":
            commit = objects.read_commit(source.gitdir, oid)
            todo += [commit["tree"]] + commit["parents"]
        elif kind == "tree":
            i = 0
            while i < len(data):
                nul = data.index(b"\0", i)
                todo.append(data[nul + 1:nul + 21].hex())
                i = nul + 21
        objects.write_object(target.gitdir, kind, data)


def clone(source_path, target_path):
    source = Repo.find(source_path)
    if os.path.exists(target_path) and os.listdir(target_path):
        raise GitError("target folder is not empty")
    target = Repo.init(target_path)
    target._write("remote", source.root + "\n")
    fetch(target)
    if source.head():
        branch = source.current_branch()
        target._write("HEAD", "ref: refs/heads/%s\n" % branch)
        tip = source.head()
        target._checkout(target.files_of(tip))
        target._write("refs/heads/" + branch, tip + "\n")
    return target


def _origin(repo):
    path = repo._read("remote")
    if not path:
        raise GitError("no remote set (this repository was not cloned)")
    return Repo.find(path)


def fetch(repo):
    """Download new history. Your own branches and files do not move."""
    origin = _origin(repo)
    for branch in origin.branches():
        tip = origin.resolve(branch)
        copy_history(origin, repo, tip)
        repo._write("refs/remotes/origin/" + branch, tip + "\n")


def pull(repo):
    """Pull is fetch and then merge."""
    fetch(repo)
    return repo.merge("origin/" + repo.current_branch())


def push(repo):
    """Upload the current branch only if nobody else moved it first.

    The other folder should be a shared copy that nobody edits by hand
    because push moves its branch and does not touch its working files.
    """
    origin = _origin(repo)
    branch, tip = repo.current_branch(), repo.head()
    if not tip:
        raise GitError("nothing to push")
    theirs = origin._read("refs/heads/" + branch)
    if theirs and theirs not in repo.ancestors(tip):
        raise GitError("push rejected: the remote has work you do not have (pull first)")
    copy_history(repo, origin, tip)
    origin._write("refs/heads/" + branch, tip + "\n")
    repo._write("refs/remotes/origin/" + branch, tip + "\n")
