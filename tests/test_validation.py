import json
from santa_portfolio.validation import Puzzle, validate_program_structure, replay_program


def test_valid_structure():
    program = [["+", 0, 0, 1], ["*", 1, 1, 2]]
    assert validate_program_structure(program) == []


def test_invalid_operator_and_register():
    program = [["^", 0, 50, 1]]
    errors = validate_program_structure(program)
    assert any("unsupported operator" in e for e in errors)
    assert any("outside 0..47" in e for e in errors)


def test_invalid_instruction_shape():
    assert validate_program_structure([["+", 0, 1]])


def test_exact_replay_and_target_coverage():
    puzzle = Puzzle("example", (3,), (1, 2, 5, 8), 9, 48)
    program = [["/", 0, 0, 1], ["-", 0, 1, 2], ["+", 0, 2, 3], ["+", 0, 3, 4]]
    result = replay_program(program, puzzle)
    assert result["valid"] is True
    assert result["targets_covered"] == 4


def test_replay_rejects_non_exact_division():
    puzzle = Puzzle("bad_division", (5, 2), (2,), 100, 48)
    program = [["/", 0, 1, 2]]
    result = replay_program(program, puzzle)
    assert result["valid"] is False
    assert "division must be exact" in result["errors"][0]


def test_read_before_write_when_destination_aliases_source():
    puzzle = Puzzle("alias", (3,), (6, 36), 100, 48)
    program = [["+", 0, 0, 0], ["*", 0, 0, 1]]
    result = replay_program(program, puzzle)
    assert result["valid"] is True


def test_replay_rejects_undefined_register():
    puzzle = Puzzle("undefined", (3,), (6,), 100, 48)
    result = replay_program([["+", 0, 2, 1]], puzzle)
    assert result["valid"] is False
    assert "undefined register" in result["errors"][0]


def test_replay_rejects_value_limit_overflow():
    puzzle = Puzzle("overflow", (9,), (81,), 50, 48)
    result = replay_program([["*", 0, 0, 1]], puzzle)
    assert result["valid"] is False
    assert "value_limit" in result["errors"][0]
