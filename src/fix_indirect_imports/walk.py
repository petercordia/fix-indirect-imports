from pathlib import Path
from typing import Iterator


def find_py_files(folder: Path) -> Iterator[Path]:
    for child in folder.iterdir():
        if child.name.startswith("."):
            continue
        if child.is_file():
            if child.name.endswith(".py"):
                yield child
        else:
            yield from find_py_files(child)
