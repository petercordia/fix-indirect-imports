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


def get_module_name(file: Path) -> str:
    reversed_components = [file.name.removesuffix(".py")]
    for name in reversed(file.parent.parts):
        if name == "src":
            break
        reversed_components.append(name)
    return ".".join(reversed(reversed_components))
