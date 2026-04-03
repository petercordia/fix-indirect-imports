import textwrap
from fix_indirect_imports.object_finder import ObjectFinder, ImportFrom, Def
import constants

class TestFileTextEquivalence:
   """Test that file reading and passing a string litteral have the same result"""

   def test_with_lib_file(self):
        file = constants.lib_root / "src/lib/core.py"
        code = file.read_text()

        file_reader = ObjectFinder(file=file)
        code_reader = ObjectFinder(code=code)

        assert file_reader.objects == code_reader.objects
       
class TestObjectFinderImports:
    """Test cases for import detection."""
    
    def test_simple_import(self):
        """Test detection of simple import statements."""
        finder = ObjectFinder(code="import os")
        assert finder.objects == {"os": ImportFrom("os")}
    
    def test_import_with_alias(self):
        """Test import with 'as' alias."""
        finder = ObjectFinder(code="import numpy as np")
        assert finder.objects == {"np": ImportFrom("numpy")}
    
    def test_from_import(self):
        """Test 'from ... import ...' statements."""
        finder = ObjectFinder(code="from pathlib import Path")
        assert finder.objects == {"Path": ImportFrom("pathlib.Path")}
    
    def test_from_import_with_alias(self):
        """Test 'from ... import ... as ...' statements."""
        finder = ObjectFinder(code="from pathlib import Path as P")
        assert finder.objects == {"P": ImportFrom("pathlib.Path")}
    
    def test_multiple_imports(self):
        """Test multiple imports in a single statement."""
        finder = ObjectFinder(code="from pathlib import Path, PurePath")
        assert finder.objects == {
            "Path": ImportFrom("pathlib.Path"),
            "PurePath": ImportFrom("pathlib.PurePath"),
        }


class TestObjectFinderDefinitions:
    """Test cases for definition detection."""
    
    def test_function_definition(self):
        """Test detection of function definitions."""
        finder = ObjectFinder(code="def hello(): pass")
        assert finder.objects == {"hello": Def.Function}
    
    def test_async_function_definition(self):
        """Test detection of async function definitions."""
        finder = ObjectFinder(code="async def fetch(): pass")
        assert finder.objects == {"fetch": Def.AsyncFunction}
    
    def test_class_definition(self):
        """Test detection of class definitions."""
        finder = ObjectFinder(code="class MyClass: pass")
        assert finder.objects == {"MyClass": Def.Class}
    
    def test_constant_assignment(self):
        """Test detection of constant assignments."""
        finder = ObjectFinder(code="PI = 3.14")
        assert finder.objects == {"PI": Def.Constant}
    
    def test_string_constant(self):
        """Test detection of string constant assignments."""
        finder = ObjectFinder(code='VERSION = "1.0"')
        assert finder.objects == {"VERSION": Def.Constant}
    
    def test_unknown_assignment(self):
        """Test detection of non-constant assignments."""
        finder = ObjectFinder(code="x = some_function()")
        assert finder.objects == {"x": Def.UnknownAssign}
    
    def test_tuple_unpacking(self):
        """Test detection of tuple unpacking assignments."""
        finder = ObjectFinder(code="a, b = 1, 2")
        assert finder.objects == {
            "a": Def.UnknownAssign,
            "b": Def.UnknownAssign,
        }


class TestObjectFinderTypeChecking:
    """Test cases for TYPE_CHECKING conditional blocks."""
    
    def test_type_checking_block(self):
        """Test that TYPE_CHECKING blocks are visited."""
        code = textwrap.dedent("""
            from typing import TYPE_CHECKING
            if TYPE_CHECKING:
                from typing import Protocol
            else:
                import pathlib
        """).strip()
        finder = ObjectFinder(code=code)
        assert finder.objects == {
            "TYPE_CHECKING": ImportFrom("typing.TYPE_CHECKING"),
            "Protocol": ImportFrom("typing.Protocol"),
        }
    
    def test_not_type_checking_block(self):
        """Test that 'not TYPE_CHECKING' blocks are visited."""
        code = textwrap.dedent("""
            from typing import TYPE_CHECKING
            if not TYPE_CHECKING:
                import foo as bar
            else:
                import zee as xee
        """).strip()
        finder = ObjectFinder(code=code)
        assert finder.objects == {
            "TYPE_CHECKING": ImportFrom("typing.TYPE_CHECKING"),
            "xee": ImportFrom("zee"),
        }
    
    def test_main_block_ignored(self):
        """Test that '__name__ == \"__main__\"' blocks are ignored."""
        code = textwrap.dedent("""
            if __name__ == "__main__":
                x = 1
        """).strip()
        finder = ObjectFinder(code=code)
        assert finder.objects == {}


class TestObjectFinderMixed:
    """Test cases with mixed imports and definitions."""
    
    def test_empty_file(self):
        """Test parsing an empty file."""
        finder = ObjectFinder(code="")
        assert finder.objects == {}
    
    def test_multiple_objects(self):
        """Test parsing multiple definitions and imports."""
        code = textwrap.dedent("""
            import os
            from pathlib import Path
            
            def process(): pass
            
            class Handler: pass
            
            TIMEOUT = 30
        """).strip()
        finder = ObjectFinder(code=code)
        assert finder.objects == {
            "os": ImportFrom("os"),
            "Path": ImportFrom("pathlib.Path"),
            "process": Def.Function,
            "Handler": Def.Class,
            "TIMEOUT": Def.Constant,
        }
