import os
import tempfile
import unittest

from nextgit.repo import Repo


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Repo.init(os.path.join(self.tmp.name, "project"))

    def write(self, path, text, repo=None):
        full = os.path.join((repo or self.repo).root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def read(self, path, repo=None):
        with open(os.path.join((repo or self.repo).root, path)) as f:
            return f.read()

    def save(self, path, text, message, repo=None):
        repo = repo or self.repo
        self.write(path, text, repo)
        repo.add(path)
        return repo.commit(message)
