import marimo

__generated_with = "0.21.1"
app = marimo.App()


@app.cell
def _():
    import ast
    from pathlib import Path

    return Path, ast


@app.cell
def _(Path):
    file = lib_root = Path(__file__).parents[1].joinpath("test_lib/src/lib/core.py")
    return (file,)


@app.cell
def _(Path, ast, file):
    class NodePrinter(ast.NodeVisitor):
        def parse(self, file: Path):
            self.visit(ast.parse(file.read_text(), filename=file))


        def generic_visit(self, node: ast.AST):
            print(type(node), ": ", node.__dict__)
            super().generic_visit(node)

    np = NodePrinter()
    np.parse(file)
    return (np,)


@app.cell
def _(file):
    print(file.read_text())
    return


@app.cell
def _(ast, np):
    np.visit(ast.parse("""#type: ignore[misc]
    if TYPE_CHECKING:
      import foo as bar
      d = 1
    elif False:
      x = 1
      y = 1
      z = 1
    else:
      import bar""", type_comments=True))
    return


@app.cell
def _(ast):
    print(ast.unparse(ast.parse("""
    import z
    from foo import bar #type: ignore[awake]
    import x #type: ignore[nope]

    x = 1
    #type: ignore[nope]
    x = 'b' #type: ignore[yep]

    def f(x: int) -> float: # type: ignore[yolo]
      return {x:x}
    """, type_comments=True)))
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
