"""Наборы входов для check.js: граничные символы и байты строк (UTF-8)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def dump(name, data):
    with open(os.path.join(HERE, name), "w") as f:
        json.dump({"inputs": ["c"], "outputs": ["is_lower", "out"] if name.endswith("edges.json") else ["out"],
                   "vectors": [[b] for b in data]}, f)


# 'p' 'a' 'z' '`' '{' 'A' 'Z' '_' '2' и байты кириллицы «п»=D0 BF, «р»=D1 80, NUL
dump("vectors_edges.json", [0x70, 0x61, 0x7A, 0x60, 0x7B, 0x41, 0x5A, 0x5F, 0x32, 0xD0, 0xBF, 0xD1, 0x80, 0x00])
dump("vectors_str_test.json", "This is a test.".encode())
dump("vectors_str_v23.json", "пронин_е_а_икбо_41_25_вариант_23".encode())
print("vectors written")
