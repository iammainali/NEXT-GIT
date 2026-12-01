"""A repository: working folder, staging area, branches and history."""
import os
import time
from collections import deque

from . import objects
from .diff import diff
from .merge import merge_lines

GITDIR = ".nextgit"


class GitError(Exception):
    pass


class Repo:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.gitdir = os.path.join(self.root, GITDIR)

    # ---------- setup and small files ----------

    @classmethod
    def init(cls, root):
        repo = cls(root)
        os.makedirs(os.path.join(repo.gitdir, "objects"), exist_ok=True)
        os.makedirs(os.path.join(repo.gitdir, "refs", "heads"), exist_ok=True)
        if repo._read("HEAD") is None:
            repo._write("HEAD", "ref: refs/heads/main\n")
        return repo

    @classmethod
    def find(cls, start="."):
        path = os.path.abspath(start)
        while not os.path.isdir(os.path.join(path, GITDIR)):
            if os.path.dirname(path) == path:
                raise GitError("not inside a repository (run init first)")
            path = os.path.dirname(path)
        return cls(path)

    def _read(self, name):
        try:
            with open(os.path.join(self.gitdir, name)) as f:
                return f.read().strip()
        except FileNotFoundError:
            return None

    def _write(self, name, text):
        path = os.path.join(self.gitdir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def _remove(self, name):
        path = os.path.join(self.gitdir, name)
        if os.path.exists(path):
            os.remove(path)

    # ---------- branches are just files holding a commit hash ----------

    def current_branch(self):
        return self._read("HEAD").split("refs/heads/", 1)[1]

    def head(self):
        return self._read("refs/heads/" + self.current_branch())

    def branches(self):
        return sorted(os.listdir(os.path.join(self.gitdir, "refs", "heads")))

    def create_branch(self, name):
        if not name or name.startswith((".", "-")) or "/" in name or " " in name:
            raise GitError("bad branch name")
        if not self.head():
            raise GitError("make a first commit before branching")
        if name in self.branches():
            raise GitError("branch %s already exists" % name)
        self._write("refs/heads/" + name, self.head() + "\n")

    def resolve(self, name):
        oid = self._read("refs/heads/" + name) or self._read("refs/remotes/" + name)
        if not oid:
            raise GitError("unknown branch %s" % name)
        return oid

    # ---------- the index (staging area) is {path: (mode, hash)} ----------

    def index(self):
        entries = {}
        for line in (self._read("nextindex") or "").split("\n"):
            if line:
                mode, oid, path = line.split(" ", 2)
                entries[path] = (mode, oid)
        return entries

    def save_index(self, entries):
        self._write("nextindex", "".join(
            "%s %s %s\n" % (mode, oid, path)
            for path, (mode, oid) in sorted(entries.items())))

    def work_files(self):
        found = []
        for folder, dirs, files in os.walk(self.root):
            dirs[:] = [d for d in dirs if d not in (GITDIR, ".git", "__pycache__")]
            for name in files:
                full = os.path.join(folder, name)
                if not os.path.islink(full):
                    found.append(os.path.relpath(full, self.root).replace(os.sep, "/"))
        return sorted(found)

    def _file_entry(self, path, store=False):
        full = os.path.join(self.root, path)
        with open(full, "rb") as f:
            data = f.read()
        oid = (objects.write_object(self.gitdir, "blob", data) if store
               else objects.hash_object("blob", data)[0])
        return ("100755" if os.access(full, os.X_OK) else "100644", oid)

    def add(self, *paths):
        entries = self.index()
        conflicts = self.conflicts()
        everything = self.work_files()
        for given in paths:
            rel = os.path.relpath(os.path.join(self.root, given), self.root)
            rel = rel.replace(os.sep, "/")
            inside = lambda p: rel == "." or p == rel or p.startswith(rel + "/")
            present = [p for p in everything if inside(p)]
            gone = [p for p in set(entries) | conflicts if inside(p) and p not in present]
            if not present and not gone:
                raise GitError("no such file: %s" % given)
            for p in present:
                entries[p] = self._file_entry(p, store=True)
            for p in gone:
                entries.pop(p, None)
            conflicts -= set(present) | set(gone)
        self.save_index(entries)
        if self._read("MERGE_HEAD"):
            self._write("MERGE_CONFLICTS", "".join(p + "\n" for p in sorted(conflicts)))

    def conflicts(self):
        return set((self._read("MERGE_CONFLICTS") or "").split("\n")) - {""}

    # ---------- commits ----------

    def files_of(self, commit_oid):
        if not commit_oid:
            return {}
        tree = objects.read_commit(self.gitdir, commit_oid)["tree"]
        return objects.read_tree(self.gitdir, tree)

    def commit(self, message, author=None):
        if self.conflicts():
            raise GitError("fix these conflicts and add them first: "
                           + " ".join(sorted(self.conflicts())))
        entries = self.index()
        merge_head = self._read("MERGE_HEAD")
        parents = [p for p in (self.head(), merge_head) if p]
        if not merge_head and entries == self.files_of(self.head()):
            raise GitError("nothing to commit")
        who = author or os.environ.get("NEXTGIT_AUTHOR", "Learner <learner@example.com>")
        when = os.environ.get("NEXTGIT_DATE", "%d +0000" % time.time())
        text = "tree %s\n" % objects.write_tree(self.gitdir, entries)
        text += "".join("parent %s\n" % p for p in parents)
        text += "author %s %s\ncommitter %s %s\n\n%s\n" % (who, when, who, when, message)
        oid = objects.write_object(self.gitdir, "commit", text.encode())
        self._write("refs/heads/" + self.current_branch(), oid + "\n")
        self._remove("MERGE_HEAD")
        self._remove("MERGE_CONFLICTS")
        return oid

    def ancestors(self, oid):
        """Walk the commit graph breadth first. History is a graph with no loops."""
        seen, queue = [], deque([oid] if oid else [])
        visited = set(queue)
        while queue:
            current = queue.popleft()
            seen.append(current)
            for parent in objects.read_commit(self.gitdir, current)["parents"]:
                if parent not in visited:
                    visited.add(parent)
                    queue.append(parent)
        return seen

    def merge_base(self, a, b):
        """A shared ancestor that no other shared ancestor comes after."""
        in_b = set(self.ancestors(b))
        common = [c for c in self.ancestors(a) if c in in_b]
        older = set()
        for c in common:
            older.update(self.ancestors(c)[1:])
        best = [c for c in common if c not in older]
        return best[0] if best else None

    # ---------- status and switching ----------

    def status(self):
        head, index = self.files_of(self.head()), self.index()
        work = {p: self._file_entry(p) for p in self.work_files()}
        both = set(head) | set(index)
        return {
            "staged": sorted(p for p in both if head.get(p) != index.get(p)),
            "changed": sorted(p for p in index if p in work and work[p] != index[p]),
            "deleted": sorted(p for p in index if p not in work),
            "untracked": sorted(p for p in work if p not in index),
            "conflicts": sorted(self.conflicts()),
        }

    def _require_clean(self):
        s = self.status()
        if self._read("MERGE_HEAD"):
            raise GitError("finish the current merge first")
        if s["staged"] or s["changed"] or s["deleted"]:
            raise GitError("commit your changes first")

    def _checkout(self, target):
        """Make the working folder and index match the files in target."""
        old = self.index()
        for path in target:
            full = os.path.join(self.root, path)
            if path not in old and os.path.exists(full):
                if os.path.isdir(full) or self._file_entry(path) != target[path]:
                    raise GitError("untracked file would be lost: " + path)
        for path in old:
            full = os.path.join(self.root, path)
            if path not in target and os.path.exists(full):
                os.remove(full)
                folder = os.path.dirname(full)
                while folder != self.root and not os.listdir(folder):
                    os.rmdir(folder)
                    folder = os.path.dirname(folder)
        for path, (mode, oid) in target.items():
            self._write_work(path, objects.read_object(self.gitdir, oid)[1], mode)
        self.save_index(target)

    def _write_work(self, path, data, mode="100644"):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(data)
        os.chmod(full, 0o755 if mode == "100755" else 0o644)

    def switch(self, name):
        if name not in self.branches():
            raise GitError("unknown branch %s" % name)
        self._require_clean()
        self._checkout(self.files_of(self.resolve(name)))
        self._write("HEAD", "ref: refs/heads/%s\n" % name)

    def diff(self):
        """Show what changed in the working folder since the last add."""
        out = []
        for path, (_, oid) in sorted(self.index().items()):
            old = objects.read_object(self.gitdir, oid)[1]
            full = os.path.join(self.root, path)
            new = b""
            if os.path.exists(full):
                with open(full, "rb") as f:
                    new = f.read()
            if old != new:
                out.append("=== " + path)
                out += diff(old.decode(errors="replace").splitlines(),
                            new.decode(errors="replace").splitlines())
        return out

    # ---------- merge ----------

    def merge(self, name):
        """Return 'up-to-date', 'fast-forward', 'merged' or 'conflict'."""
        self._require_clean()
        ours, theirs = self.head(), self.resolve(name)
        if not ours:
            self._checkout(self.files_of(theirs))
            self._write("refs/heads/" + self.current_branch(), theirs + "\n")
            return "fast-forward"
        base = self.merge_base(ours, theirs)
        if base == theirs:
            return "up-to-date"
        if base == ours:  # we have nothing new so just move the pointer
            self._checkout(self.files_of(theirs))
            self._write("refs/heads/" + self.current_branch(), theirs + "\n")
            return "fast-forward"

        b, o, t = self.files_of(base), self.files_of(ours), self.files_of(theirs)
        result, clashes = {}, {}
        for path in sorted(set(b) | set(o) | set(t)):
            was, mine, yours = b.get(path), o.get(path), t.get(path)
            if mine == yours or yours == was:
                chosen = mine
            elif mine == was:
                chosen = yours
            else:
                chosen, clash = self._merge_file(was, mine, yours, name)
                if clash is not None:
                    clashes[path] = clash
            if chosen:
                result[path] = chosen
        for path in result:
            if any(other.startswith(path + "/") for other in result):
                raise GitError("%s is a file on one side and a folder on the other" % path)

        self._checkout(result)
        self._write("MERGE_HEAD", theirs + "\n")
        for path, data in clashes.items():
            self._write_work(path, data)
        if clashes:
            self._write("MERGE_CONFLICTS", "".join(p + "\n" for p in clashes))
            return "conflict"
        self.commit("Merge branch '%s'" % name)
        return "merged"

    def _merge_file(self, was, mine, yours, name):
        """Both sides changed one file. Return (entry, conflict bytes or None)."""
        def data(entry):
            return objects.read_object(self.gitdir, entry[1])[1] if entry else b""

        if not mine or not yours:  # one side deleted what the other edited
            return mine or yours, data(mine or yours)
        old, a, c = data(was), data(mine), data(yours)
        if b"\0" in old + a + c:  # binary files cannot be merged by lines
            return mine, a
        lines, conflict = merge_lines(
            *[x.decode("utf-8", "surrogateescape").splitlines(True) for x in (old, a, c)],
            their_name=name)
        merged = "".join(lines).encode("utf-8", "surrogateescape")
        mode = yours[0] if was and mine[0] == was[0] else mine[0]
        if conflict:
            return mine, merged
        return (mode, objects.write_object(self.gitdir, "blob", merged)), None
