import os
import zlib
import hashlib
from helper import *

def hash_object(data, object_type, write=True) -> str:
    if isinstance(data, str): data = data.encode("utf-8")
    header = f"{object_type} {len(data)}\x00".encode("utf-8")
    full_data = header + data

    hash_obj = hashlib.sha1(full_data).hexdigest()
    hash_dir = f".git/objects/{hash_obj[:2]}"

    if write:
        os.makedirs(hash_dir, exist_ok=True)
        write_file(f"{hash_dir}/{hash_obj[2:]}", zlib.compress(full_data))

    return hash_obj

def read_object(hash_prefix) -> tuple[str, bytes]:
    hash_dir = f".git/objects/{hash_prefix[:2]}"
    if not os.path.isdir(hash_dir): raise FileNotFoundError(f"Objet introuvable : {hash_prefix}")

    all_files = os.listdir(hash_dir)
    objects = []

    for file in all_files:
        if file.startswith(hash_prefix[2:]):
            objects.append(file)

    if not objects: raise FileNotFoundError(f"Objet introuvable : {hash_prefix}")
    if len(objects) > 1: raise ValueError(f"Préfixe ambigu : {hash_prefix}")

    raw_data = zlib.decompress(read_file(f"{hash_dir}/{objects[0]}"))
    header, content = raw_data.split(b"\x00", maxsplit=1)
    obj_type, _size = header.decode("utf-8").split()
    return obj_type, content