import doctest
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "docs" / "reference.md"


def test_the_examples_in_the_reference_run_as_written() -> None:
    result = doctest.testfile(str(REFERENCE), module_relative=False)
    assert result.attempted > 10
    assert result.failed == 0
