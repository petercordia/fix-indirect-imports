import marimo

__generated_with = "0.21.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    from fix_indirect_imports.walk import find_py_files

    return Path, find_py_files


@app.cell
def _(Path, find_py_files):
    lib_root = Path(__file__).parents[1].joinpath("test_lib")
    lib_files = sorted(find_py_files(lib_root))
    lib_files
    return


@app.cell
def _(Path, find_py_files):
    app_root = Path(__file__).parents[1].joinpath("test_app")
    app_files = sorted(find_py_files(app_root))
    app_files
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
