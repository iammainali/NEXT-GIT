from nextgit.repo import GitError
from tests.helpers import RepoCase

POEM = "line1\nline2\nline3\nline4\nline5\n"


class Merge(RepoCase):
    def fork(self, ours, theirs):
        """Start from POEM and change it differently on two branches."""
        self.save("poem.txt", POEM, "start")
        self.repo.create_branch("other")
        self.repo.switch("other")
        self.save("poem.txt", theirs, "their change")
        self.repo.switch("main")
        if ours != POEM:
            self.save("poem.txt", ours, "my change")
        return self.repo.merge("other")

    def test_fast_forward(self):
        self.assertEqual(self.fork(POEM, POEM.replace("line1", "new")), "fast-forward")

    def test_different_lines_merge_cleanly(self):
        result = self.fork(POEM.replace("line1", "mine"), POEM.replace("line5", "yours"))
        self.assertEqual(result, "merged")
        self.assertEqual(self.read("poem.txt"), "mine\nline2\nline3\nline4\nyours\n")

    def test_same_line_conflicts_then_resolves(self):
        result = self.fork(POEM.replace("line3", "mine"), POEM.replace("line3", "yours"))
        self.assertEqual(result, "conflict")
        self.assertIn("<<<<<<< HEAD\nmine\n=======\nyours\n>>>>>>> other\n",
                      self.read("poem.txt"))
        with self.assertRaises(GitError):
            self.repo.commit("too early")
        self.write("poem.txt", POEM.replace("line3", "both"))
        self.repo.add("poem.txt")
        merged = self.repo.commit("resolved")
        self.assertEqual(len(self.repo.ancestors(merged)), 4)

    def test_neighbour_lines_conflict(self):
        result = self.fork(POEM.replace("line2", "mine"), POEM.replace("line3", "yours"))
        self.assertEqual(result, "conflict")

    def test_same_change_on_both_sides_is_fine(self):
        same = POEM.replace("line3", "agreed")
        self.assertEqual(self.fork(same, same), "merged")

    def test_delete_against_edit_conflicts(self):
        self.save("a.txt", "one\n", "start")
        self.repo.create_branch("other")
        self.repo.switch("other")
        self.save("a.txt", "edited\n", "edit")
        self.repo.switch("main")
        import os
        os.remove(os.path.join(self.repo.root, "a.txt"))
        self.repo.add("a.txt")
        self.repo.commit("delete")
        self.assertEqual(self.repo.merge("other"), "conflict")
