"""Three way merge: compare both sides with the version they started from."""
from .diff import matches


def merge_lines(base, ours, theirs, their_name="theirs"):
    """Return (merged lines, had a conflict). Lines keep their line endings."""
    in_ours = dict(matches(base, ours))
    in_theirs = dict(matches(base, theirs))
    # Anchors are base lines that both sides left alone.
    anchors = [(i, in_ours[i], in_theirs[i]) for i in range(len(base))
               if i in in_ours and i in in_theirs]
    anchors.append((len(base), len(ours), len(theirs)))

    out, conflict, b, o, t = [], False, 0, 0, 0
    for bi, oi, ti in anchors:
        old, mine, yours = base[b:bi], ours[o:oi], theirs[t:ti]
        if mine == old:
            out += yours          # only they changed it
        elif yours == old or mine == yours:
            out += mine           # only I changed it, or we agree
        else:
            conflict = True       # both changed it in different ways
            out += ["<<<<<<< HEAD\n"] + _ended(mine) + ["=======\n"]
            out += _ended(yours) + [">>>>>>> %s\n" % their_name]
        if bi < len(base):
            out.append(base[bi])
        b, o, t = bi + 1, oi + 1, ti + 1
    return out, conflict


def _ended(lines):
    """Make sure the last line ends with a newline so markers sit alone."""
    if lines and not lines[-1].endswith("\n"):
        return lines[:-1] + [lines[-1] + "\n"]
    return lines
