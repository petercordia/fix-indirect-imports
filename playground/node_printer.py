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
    return


@app.cell
def _(file):
    print(file.read_text())
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
