from pathlib import Path
from dataclasses import dataclass
from enum import auto, StrEnum
import ast


#  might want to add {ast.Try, ast.With, ast.For, ast.While, ast.TryStar}
_SILENT_PASS_THROUGH = [ast.Module]

@dataclass(slots=True, frozen=True)
class ImportFrom:
    source: str

class Def(StrEnum):
    Function = auto()
    AsyncFunction = auto()
    Class = auto()
    Constant = auto()
    UnknownAssign = auto()

class ObjectFinder(ast.NodeVisitor):
    """This class finds all objects that are defined in the global scope of a
    module, and tries to characterise what kind of object they are and, if
    they're imported, where they're imported from.
    """
    
    objects: dict[str, Def | ImportFrom]

    def __init__(self, file: Path | None = None, code: str | None = None):
        self.objects = {}
        if file is not None:
            self.visit(ast.parse(file.read_text(), filename=file))
        if code is not None:
            self.visit(ast.parse(code, filename="string literal"))

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.objects[alias.asname or alias.name] = ImportFrom(alias.name)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        assert node.level == 0, "relative imports are not supported"
        for alias in node.names:
            assert alias.name != "*", "* imports are not supported"
            self.objects[alias.asname or alias.name] = ImportFrom(
                ".".join([node.module, alias.name])
            )

    def visit_Assign(self, node: ast.Assign):
        if len(node.targets) == 1 and isinstance(node.value, ast.Constant):
            # The happy path :)
            self.objects[node.targets[0].id] = Def.Constant
            return
        for target in node.targets:
            if isinstance(target, ast.Name):
                self.objects[target.id] = Def.UnknownAssign
            elif isinstance(target, ast.Tuple):
                for t in target.elts:
                    self.objects[t.id] = Def.UnknownAssign
            else:
                raise NotImplementedError

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self.objects[node.name] = Def.Function

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self.objects[node.name] = Def.AsyncFunction

    def visit_ClassDef(self, node: ast.ClassDef):
        self.objects[node.name] = Def.Class

    def visit_If(self, node: ast.If):
        if ast.unparse(node.test) == "TYPE_CHECKING":
            for child in node.body:
                self.visit(child)
        elif ast.unparse(node.test) == "not TYPE_CHECKING":
            for child in node.orelse:
                self.visit(child)
        elif ast.unparse(node.test) == "__name__ == '__main__'":
            pass
        else:
            raise NotImplementedError

    def generic_visit(self, node: ast.AST):
        if type(node) not in _SILENT_PASS_THROUGH:
            print("underspecified node: ", type(node), ": ", node.__dict__)
        super().generic_visit(node)

