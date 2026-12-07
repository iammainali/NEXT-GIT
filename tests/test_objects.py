import os
import shutil
import subprocess
import unittest

from nextgit import objects
from tests.helpers import RepoCase


class Objects(RepoCase):
    def test_known_hash_from_git_book(self):
        oid, _ = objects.hash_object("blob", b"what is up, doc?")
        self.assertEqual(oid, "bd9dbf5aae1a3862dd1526723246b20206e5fc37")

    def test_same_content_is_stored_once(self):
        a = objects.write_object(self.repo.gitdir, "blob", b"hello")
        b = objects.write_object(self.repo.gitdir, "blob", b"hello")
        self.assertEqual(a, b)

    @unittest.skipUnless(shutil.which("git"), "needs real git to compare")
    def test_real_git_accepts_our_repository(self):
        self.save("a.txt", "one\n", "first")
        self.save("lib/b.txt", "two\n", "second")
        self.save("lib.txt", "three\n", "third")  # checks folder sort order

        def git(*args):
            env = dict(os.environ, GIT_DIR=self.repo.gitdir)
            return subprocess.run(["git", *args], env=env, check=True,
                                  capture_output=True, text=True).stdout

        git("fsck", "--strict")
        self.assertEqual(git("log", "--format=%s").split(), ["third", "second", "first"])


if __name__ == "__main__":
    unittest.main()
