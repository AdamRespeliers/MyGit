from objects import *

def write_tree(entries) -> str:
    items = []
    subdirs = {}

    for entry in entries:
        name, slash, rest = entry.path.partition("/")
        if slash: subdirs.setdefault(name, []).append(entry._replace(path=rest))
        else: items.append((name, entry.mode, entry.sha1))

    for name, sub_entries in subdirs.items():
        items.append((name, 0o40000, bytes.fromhex(write_tree(sub_entries))))

    items.sort(key=lambda i: i[0].encode("utf-8") + (b"/" if i[1] == 0o40000 else b""))
    data = b"".join(f"{mode:o} {name}".encode("utf-8") + b"\x00" + sha for name, mode, sha in items)
    return hash_object(data, "tree")

def read_tree(data) -> list[tuple[int, str, str]]:
    i = 0
    files = []

    while i < len(data):
        nul = data.index(b"\x00", i)

        start = data[i:nul].decode("utf-8")
        sha = data[nul + 1:nul + 21]

        mode, name = start.split(" ", maxsplit=1)
        sha = sha.hex()

        files.append((int(mode, 8), name, sha))
        i = nul + 21
    return files

def tree_changed(commit, tree) -> bool:
    _, data = read_object(commit)
    parent_tree = data.split(b"\n")[0].decode("utf-8").removeprefix("tree ")
    return tree != parent_tree