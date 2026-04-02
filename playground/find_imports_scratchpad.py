import marimo

__generated_with = "0.21.1"
app = marimo.App()


@app.cell
def _():
    import ast
    from enum import StrEnum, auto
    from pathlib import Path
    from dataclasses import dataclass

    return Path, StrEnum, ast, auto, dataclass


@app.cell
def _(Path):
    file = lib_root = Path(__file__).parents[1].joinpath("test_lib/src/lib/core.py")
    return (file,)


@app.cell
def _(StrEnum, auto, dataclass):
    @dataclass(slots=True, frozen=True)
    class ImportFrom:
        source: str

    class Def(StrEnum):
        Function = auto()
        AsyncFunction = auto()
        Class = auto()
        Constant = auto()
        UnknownAssign = auto()
        # WeakSingleton = auto()
    return Def, ImportFrom


@app.cell
def _(Def, ImportFrom, Path, ast, file):
    #  might want to add {ast.Try, ast.With, ast.For, ast.While, ast.TryStar}
    _SILENT_PASS_THROUGH = [ast.Module]


    class ObjectFinder(ast.NodeVisitor):
        objects: dict[str, Def | ImportFrom]

        def __init__(self, file: Path | None = None):
            self.objects = {}
            if file is not None:
                self.visit(ast.parse(file.read_text(), filename=file))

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


    of = ObjectFinder(file)
    of.objects
    return (of,)


@app.cell
def _(file):
    print(file.read_text())
    return


@app.cell
def _(ast, of):
    of.objects.clear()
    of.visit(ast.parse("""
    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
      import foo as bar
    else:
      import bar

    from dataclasses import dataclass
    import plotly.express as px
    import foo
    import foo.bar

    def f(x):
      y = x + 1
      return x + y

    g = f

    A_HUNDRED = 100

    @dataclass
    class C:
      a: int

    c = C()
    """))
    of.objects
    return


@app.cell
def _():
    1 if False else 2 if False else 3
    return


@app.cell
def _(ast):
    ast.parse("TYPE_CHECKING").body[0].__dict__
    return


@app.cell
def _(ast):
    ast.parse("not TYPE_CHECKING").body[0].value.__dict__
    return


@app.cell
def _(ast):
    ast.unparse(ast.parse("TYPE_CHECKING").body[0])
    return


@app.cell
def _(ast):
    ast.unparse(ast.parse("not TYPE_CHECKING"))
    return


@app.cell
def _(ast):
    ast.unparse(ast.parse("""__name__=="__main__" """))
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
