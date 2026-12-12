import os
import struct
import hashlib
import collections
from helper import *

IndexEntry = collections.namedtuple('IndexEntry', [
    'ctime_s', 'ctime_n', 'mtime_s', 'mtime_n', 'dev', 'ino', 'mode',
    'uid', 'gid', 'size', 'sha1', 'flags', 'path',
])

def write_index(entries):
    entries = sorted(entries, key=lambda e: e[-1].encode("utf-8"))
    file = struct.pack(">4sII", b"DIRC", 2, len(entries))

    for entry in entries:
        entry_header = struct.pack(
            ">10I20sH",
            entry.ctime_s, entry.ctime_n, entry.mtime_s, entry.mtime_n,
            entry.dev, entry.ino, entry.mode, entry.uid, entry.gid,
            entry.size, entry.sha1, entry.flags
        )

        path_bytes = entry.path.encode("utf-8")
        raw_entry = entry_header + path_bytes + b"\x00"

        padding_len = (8 - (len(raw_entry) % 8)) % 8
        file += raw_entry + (b"\x00" * padding_len)

    sha1 = hashlib.sha1(file).digest()
    file += bytes(sha1)

    write_file(".git/index", file)

def read_index():
    if not os.path.isfile(".git/index"):
        return []

    data = read_file(".git/index")

    sha1 = hashlib.sha1(data[:-20]).digest()
    signature, version, num_entries = struct.unpack('>4sII', data[:12])

    if sha1 != data[-20:]: raise ValueError("Le checksum n'est pas valide")
    if signature != b"DIRC": raise ValueError("La signature n'est pas valide")
    if version != 2: raise ValueError("La version n'est pas valide")

    pos = 0
    entries = []
    entry_data = data[12:-20]

    for _ in range(num_entries):
        fields = struct.unpack(">10I20sH", entry_data[pos:pos+62])
        nul_pos = entry_data.index(b"\x00", pos + 62)
        path = entry_data[pos + 62: nul_pos].decode("utf-8")

        entry = IndexEntry(*(fields + (path,)))

        raw_len = (nul_pos - pos) + 1
        entry_len = raw_len + (8 - raw_len % 8) % 8
        pos += entry_len
        entries.append(entry)

    return entries