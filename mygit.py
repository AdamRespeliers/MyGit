import os
import sys
import time
import argparse
from tree import *
from index import *
from helper import *
from objects import *
from pathlib import Path

branch = "master"

def init():
    if os.path.exists('.git'): raise FileExistsError("Le dépôt existe déjà")

    os.makedirs(".git/")
    for name in ["objects/", "refs/heads/"]:
        os.makedirs(".git/" + name)
    write_file(".git/HEAD", b"ref: refs/heads/master\n")
    print("dépôt initialisé avec succès")


def list_working_files(root=".") -> list[str]:
    return [
        os.path.normpath(f.as_posix())
        for f in Path(root).rglob("*")
        if f.is_file() and ".git" not in f.parts
    ]


def get_local_branch_hash(branch="master") -> str:
    if not os.path.exists(".git/refs/heads/" + branch): return None
    return read_file(".git/refs/heads/" + branch).decode("utf-8").strip()


def add(paths):
    if not os.path.exists('.git'): raise FileNotFoundError("Le dépôt n'existe pas")

    entries = read_index()
    files = []
    for p in paths:
        files += list_working_files(p) if os.path.isdir(p) else [p]
    paths = files

    for path in paths:
        path = os.path.normpath(path)
        entries = [e for e in entries if e.path != path]

        content = read_file(path)
        hash_obj = hash_object(content, "blob")

        stat = os.stat(path)
        ctime_s = int(stat.st_ctime)
        ctime_ns = stat.st_ctime_ns % 1_000_000_000
        mtime_s = int(stat.st_mtime)
        mtime_ns = stat.st_mtime_ns % 1_000_000_000
        dev = stat.st_dev & 0xFFFFFFFF
        ino = stat.st_ino & 0xFFFFFFFF
        mode = 0o100755 if stat.st_mode & 0o111 else 0o100644
        uid = stat.st_uid
        gid = stat.st_gid
        file_size = stat.st_size
        hash_obj = bytes.fromhex(hash_obj)

        path_bytes = path.encode("utf-8")
        flags = min(len(path_bytes), 0xFFF)

        entry = IndexEntry(ctime_s, ctime_ns, mtime_s, mtime_ns, dev, ino, mode, uid, gid, file_size, hash_obj, flags, path)
        entries.append(entry)

    write_index(entries)

def status():
    indexed = {e.path: e.sha1 for e in read_index()}
    files = set(list_working_files())

    created = sorted(files - indexed.keys())
    deleted = sorted(indexed.keys() - files)
    modified = sorted(
        p for p in files & indexed.keys()
        if bytes.fromhex(hash_object(read_file(p), "blob", write=False)) != indexed[p]
    )

    for title, paths in (("Created", created), ("Deleted", deleted), ("Modified", modified)):
        if paths:
            print(f"{title}:\n")
            for path in paths:
                print(path)
            print()

def lsfiles():
    entries = read_index()
    for entry in entries:
        print(f"{entry.path}")

def commit(message, author, email):
    entries = read_index()
    if not entries:
        print("Index vide")
        return

    tree = write_tree(entries)
    parent = get_local_branch_hash(branch)

    if parent and not tree_changed(parent, tree):
        print("L'index n'a pas changé")
        return

    offset = time.localtime().tm_gmtoff
    hours, minutes = divmod(abs(offset) // 60, 60)
    when = f"{int(time.time())} {'+' if offset >= 0 else '-'}{hours:02}{minutes:02}"
    who = f"{author} <{email}> {when}"

    lines = [f"tree {tree}"]
    if parent:
        lines.append(f"parent {parent}")
    lines += [f"author {who}", f"committer {who}", "", message, ""]

    sha1 = hash_object("\n".join(lines), "commit")
    write_file(".git/refs/heads/" + branch, (sha1 + "\n"), "w")
    print(f"Commit créé : {sha1}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="mygit")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("add").add_argument("paths", nargs="+")
    sub.add_parser("status")
    sub.add_parser("ls-files")
    sub.add_parser("commit").add_argument("-m", "--message", required=True)
    args = parser.parse_args()

    if args.cmd == "init": init()
    elif args.cmd == "add": add(args.paths)
    elif args.cmd == "status": status()
    elif args.cmd == "ls-files": lsfiles()
    elif args.cmd == "commit": commit(args.message, "Adam Respeliers", "adamrespeliers@gmail.com")