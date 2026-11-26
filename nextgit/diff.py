"""Line comparison using the longest common subsequence.

The table is classic dynamic programming. Real Git uses the faster
Myers algorithm but the idea is the same: keep the most lines possible.
"""


def matches(a, b):
    """Return pairs (i, j) where a[i] == b[j] in the longest common subsequence."""
    n, m = len(a), len(b)
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if a[i] == b[j]:
                table[i][j] = table[i + 1][j + 1] + 1
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        if a[i] == b[j]:
            pairs.append((i, j))
            i, j = i + 1, j + 1
        elif table[i + 1][j] >= table[i][j + 1]:
            i += 1
        else:
            j += 1
    return pairs


def diff(a, b):
    """Return lines marked with ' ' (same), '-' (removed) or '+' (added)."""
    out, i, j = [], 0, 0
    for x, y in matches(a, b) + [(len(a), len(b))]:
        out += ["-" + line for line in a[i:x]]
        out += ["+" + line for line in b[j:y]]
        if x < len(a):
            out.append(" " + a[x])
        i, j = x + 1, y + 1
    return out
