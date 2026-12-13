"""Run the experiments behind docs/RESULTS.md: python3 -m experiments.run"""
import os
import random
import shutil
import subprocess
import tempfile

from nextgit import objects, remote
from nextgit.merge import merge_lines
from nextgit.repo import GitError, Repo


def write(repo, path, text):
    with open(os.path.join(repo.root, path), "w") as f:
        f.write(text)
    repo.add(path)


def count_objects(repo):
    return sum(len(files) for _, _, files in os.walk(os.path.join(repo.gitdir, "objects")))


def real_git_merge(folder, base, ours, theirs):
    """Ask real Git to merge three versions. Return (text, had a conflict)."""
    paths = []
    for name, lines in (("HEAD", ours), ("base", base), ("other", theirs)):
        paths.append(os.path.join(folder, name))
        with open(paths[-1], "w") as f:
            f.writelines(lines)
    done = subprocess.run(["git", "merge-file", "-p", "-L", "HEAD", "-L", "base",
                           "-L", "other", *paths], capture_output=True, text=True)
    return done.stdout, done.returncode > 0


def edit(lines, rng):
    lines = list(lines)
    for _ in range(rng.randint(1, 2)):
        at = rng.randrange(len(lines))
        kind = rng.choice(["change", "insert", "delete"])
        new = "new %d\n" % rng.randrange(10000)
        if kind == "change":
            lines[at] = new
        elif kind == "insert":
            lines.insert(at, new)
        elif len(lines) > 1:
            del lines[at]
    return lines


def main():
    with tempfile.TemporaryDirectory() as tmp:
        server = Repo.init(os.path.join(tmp, "server"))

        print("1. Same hash as real Git")
        ours = objects.hash_object("blob", b"hello git\n")[0]
        theirs = subprocess.run(["git", "hash-object", "--stdin"], input="hello git\n",
                                capture_output=True, text=True).stdout.strip()
        print("  mine", ours)
        print("  git ", theirs)
        print("  equal:", ours == theirs)

        print("2. New objects made by each commit")
        for i in range(100):
            write(server, "file%03d.txt" % i, "file number %d\n" % i)
        server.commit("add 100 files")
        first = count_objects(server)
        write(server, "file000.txt", "changed\n")
        server.commit("change one file")
        print("  first commit with 100 files:", first)
        print("  change one of them:", count_objects(server) - first)

        print("3. Random merges compared with real Git")
        rng = random.Random(7)
        trials, same_verdict, clean_both, same_text = 500, 0, 0, 0
        for _ in range(trials):
            base = ["line %d\n" % i for i in range(rng.randint(4, 15))]
            a, b = edit(base, rng), edit(base, rng)
            mine, clash = merge_lines(base, a, b, "other")
            text, git_clash = real_git_merge(tmp, base, a, b)
            same_verdict += clash == git_clash
            if not clash and not git_clash:
                clean_both += 1
                same_text += "".join(mine) == text
        print("  trials:", trials)
        print("  same answer on conflict or clean:", same_verdict)
        print("  both clean:", clean_both)
        print("  identical result when both clean:", same_text)

        print("4. Two people push to one server")
        asha = remote.clone(server.root, os.path.join(tmp, "asha"))
        ben = remote.clone(server.root, os.path.join(tmp, "ben"))
        write(asha, "asha.txt", "from asha\n")
        asha.commit("asha adds a file")
        write(ben, "ben.txt", "from ben\n")
        ben.commit("ben adds a file")
        remote.push(asha)
        print("  asha push: accepted")
        try:
            remote.push(ben)
        except GitError as error:
            print("  ben push:", error)
        print("  ben pull:", remote.pull(ben))
        remote.push(ben)
        print("  ben push: accepted")

        print("5. The server is deleted")
        before = len(server.ancestors(server.head()))
        shutil.rmtree(server.root)
        print("  commits on server before:", before)
        print("  commits still in ben copy:", len(ben.ancestors(ben.head())))


if __name__ == "__main__":
    main()
