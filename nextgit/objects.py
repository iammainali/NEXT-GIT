"""The object store. It is a dictionary on disk: hash -> content.

Three kinds of object exist, stored in the same byte format real Git uses:
  blob    the bytes of one file
  tree    one folder: a list of (mode, name, hash)
  commit  one tree, the parent commits, who, when and why
"""
import hashlib
import os
import zlib


def hash_object(kind, data):
    """Return (hash, full bytes). The hash covers a header plus the content."""
    full = kind.encode() + b" " + str(len(data)).encode() + b"\0" + data
    return hashlib.sha1(full).hexdigest(), full


def object_path(gitdir, oid):
    return os.path.join(gitdir, "objects", oid[:2], oid[2:])


def write_object(gitdir, kind, data):
    oid, full = hash_object(kind, data)
    path = object_path(gitdir, oid)
    if not os.path.exists(path):  # same content is only stored once
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(zlib.compress(full))
    return oid


def read_object(gitdir, oid):
    with open(object_path(gitdir, oid), "rb") as f:
        full = zlib.decompress(f.read())
    if hashlib.sha1(full).hexdigest() != oid:
        raise ValueError("object %s is damaged" % oid)
    header, data = full.split(b"\0", 1)
    return header.split()[0].decode(), data


def write_tree(gitdir, files):
    """Turn {"a/b.txt": (mode, blob hash)} into nested tree objects."""
    here, folders = {}, {}
    for path, entry in files.items():
        name, _, rest = path.partition("/")
        if rest:
            folders.setdefault(name, {})[rest] = entry
        else:
            here[name] = entry
    for name, inner in folders.items():
        here[name] = ("40000", write_tree(gitdir, inner))

    def order(name):  # Git sorts a folder as if its name ended with "/"
        return name.encode() + (b"/" if here[name][0] == "40000" else b"")

    data = b""
    for name in sorted(here, key=order):
        mode, oid = here[name]
        data += mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(oid)
    return write_object(gitdir, "tree", data)


def read_tree(gitdir, oid, prefix=""):
    """Flatten a tree back into {path: (mode, blob hash)}."""
    _, data = read_object(gitdir, oid)
    files, i = {}, 0
    while i < len(data):
        space = data.index(b" ", i)
        nul = data.index(b"\0", space)
        mode = data[i:space].decode()
        name = data[space + 1:nul].decode()
        child = data[nul + 1:nul + 21].hex()
        i = nul + 21
        if name in ("", ".", "..", ".nextgit") or "/" in name:
            raise ValueError("unsafe name in tree: %r" % name)
        if mode == "40000":
            files.update(read_tree(gitdir, child, prefix + name + "/"))
        else:
            files[prefix + name] = (mode, child)
    return files


def read_commit(gitdir, oid):
    kind, data = read_object(gitdir, oid)
    if kind != "commit":
        raise ValueError("%s is a %s and not a commit" % (oid, kind))
    head, _, message = data.decode().partition("\n\n")
    commit = {"parents": [], "message": message.rstrip("\n")}
    for line in head.split("\n"):
        key, _, value = line.partition(" ")
        if key == "parent":
            commit["parents"].append(value)
        else:
            commit[key] = value
    return commit
