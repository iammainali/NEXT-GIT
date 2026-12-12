import os

from nextgit import remote
from nextgit.repo import GitError
from tests.helpers import RepoCase


class Teamwork(RepoCase):
    def test_second_push_is_rejected_until_pull(self):
        self.save("a.txt", "start\n", "start")
        asha = remote.clone(self.repo.root, os.path.join(self.tmp.name, "asha"))
        ben = remote.clone(self.repo.root, os.path.join(self.tmp.name, "ben"))
        self.save("asha.txt", "hi\n", "asha work", asha)
        self.save("ben.txt", "yo\n", "ben work", ben)
        remote.push(asha)
        with self.assertRaises(GitError):
            remote.push(ben)
        self.assertEqual(remote.pull(ben), "merged")
        remote.push(ben)
        self.assertEqual(remote.pull(asha), "fast-forward")
        self.assertEqual(self.read("ben.txt", asha), "yo\n")

    def test_clone_keeps_full_history_without_the_server(self):
        self.save("a.txt", "1\n", "one")
        self.save("a.txt", "2\n", "two")
        copy = remote.clone(self.repo.root, os.path.join(self.tmp.name, "copy"))
        import shutil
        shutil.rmtree(self.repo.root)
        self.assertEqual(len(copy.ancestors(copy.head())), 2)
