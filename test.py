import linecache
from pathlib import Path

import cydoctest
import memory_allocator
import memory_allocator.test
import memory_allocator.memory_allocator


# The actual tests.

cydoctest.testmod(memory_allocator.test, verbose=True)
cydoctest.testmod(memory_allocator.memory_allocator, verbose=True)


def test_traceback_sources():
    """The installed wheel must contain the sources named by Cython frames."""
    owner = memory_allocator.test.TestMemoryAllocator()
    other = memory_allocator.test.TestMemoryAllocator()
    pointer = owner.malloc(1)
    try:
        other.realloc(pointer, 2)
    except ValueError as error:
        package_dir = Path(memory_allocator.__file__).parent
        seen = set()
        linecache.clearcache()
        traceback = error.__traceback__
        while traceback is not None:
            filename = traceback.tb_frame.f_code.co_filename
            if filename.startswith('memory_allocator/') and filename.endswith('.pyx'):
                source = package_dir / filename.removeprefix('memory_allocator/')
                expected = source.read_text(encoding='utf-8').splitlines()[traceback.tb_lineno - 1]
                # No module_globals: this checks packaging on Python versions
                # which still need CPython gh-164290 for extension loaders.
                assert linecache.getline(filename, traceback.tb_lineno).rstrip('\n') == expected
                seen.add(source.name)
            traceback = traceback.tb_next
        assert seen == {'test.pyx', 'memory_allocator.pyx'}, seen
    else:
        raise AssertionError('reallocating another allocator\'s pointer must fail')


test_traceback_sources()
