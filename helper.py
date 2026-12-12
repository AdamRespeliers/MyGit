def write_file(path: str, data: bytes, mode="wb"):
    with open(path, mode) as f:
        f.write(data)

def read_file(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()