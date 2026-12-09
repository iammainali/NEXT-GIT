import os

from nextgit.repo import GitError
from tests.helpers import RepoCase


class Branches(RepoCase):
    def test_switch_changes_files(self):
        self.save("a.txt", "main\n", "first")
        self.repo.create_branch("idea")
        self.repo.switch("idea")
        self.save("new/b.txt", "idea\n", "second")
        self.repo.switch("main")
        self.assertFalse(os.path.exists(os.path.join(self.repo.root, "new")))

    def test_switch_refuses_to_lose_work(self):
        self.save("a.txt", "one\n", "first")
        self.repo.create_branch("idea")
        self.write("a.txt", "not saved\n")
        with self.assertRaises(GitError):
            self.repo.switch("idea")

    def test_diff_shows_changed_line(self):
        self.save("a.txt", "one\ntwo\n", "first")
        self.write("a.txt", "one\nTWO\n")
        self.assertEqual(self.repo.diff(), ["=== a.txt", " one", "-two", "+TWO"])
