import marimo

__generated_with = "0.21.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    from fix_indirect_imports.files import find_py_files, get_module_name

    return Path, find_py_files, get_module_name


@app.cell
def _(Path, find_py_files):
    lib_root = Path(__file__).parents[1].joinpath("test_lib")
    lib_files = sorted(find_py_files(lib_root))
    lib_files
    return (lib_files,)


@app.cell
def _(get_module_name, lib_files):
    [get_module_name(f) for f in lib_files]
    return


@app.cell
def _(Path, find_py_files):
    app_root = Path(__file__).parents[1].joinpath("test_app")
    app_files = sorted(find_py_files(app_root))
    app_files
    return (app_files,)


@app.cell
def _(app_files, get_module_name):
    [get_module_name(f) for f in app_files]
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
