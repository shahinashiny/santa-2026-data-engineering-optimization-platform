"""Structural and optional full semantic validation for Elf Calculator programs."""
from __future__ import annotations
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

OPERATORS = {"+", "-", "*", "/"}
MAX_REGISTERS = 48
MAX_INSTRUCTIONS = 4096
MAX_PROGRAM_BYTES = 131072

@dataclass(frozen=True)
class Puzzle:
    puzzle_id: str
    starting_values: tuple[int, ...]
    targets: tuple[int, ...]
    value_limit: int
    registers: int


def parse_program(program_text: str) -> list[list[Any]]:
    """Parse a JSON-serialized instruction list, raising ValueError on malformed data."""
    try:
        program = json.loads(program_text)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"invalid program JSON: {exc}") from exc
    if not isinstance(program, list):
        raise ValueError("program must be a JSON array")
    return program


def validate_program_structure(program: Any, program_text: str | None = None) -> list[str]:
    """Validate the parts that can be checked without puzzle seeds/targets."""
    errors: list[str] = []
    if not isinstance(program, list):
        return ["program must be a JSON array"]
    if len(program) > MAX_INSTRUCTIONS:
        errors.append(f"instruction count exceeds {MAX_INSTRUCTIONS}")
    if program_text is not None and len(program_text.encode("utf-8")) > MAX_PROGRAM_BYTES:
        errors.append(f"serialized program exceeds {MAX_PROGRAM_BYTES} UTF-8 bytes")
    for step, instruction in enumerate(program, start=1):
        prefix = f"step {step}"
        if not isinstance(instruction, list) or len(instruction) != 4:
            errors.append(f"{prefix}: instruction must be a four-element array")
            continue
        operator, source_a, source_b, destination = instruction
        if not isinstance(operator, str) or operator not in OPERATORS:
            errors.append(f"{prefix}: unsupported operator {operator!r}")
        for label, register in (("source_a", source_a), ("source_b", source_b), ("destination", destination)):
            if type(register) is not int:
                errors.append(f"{prefix}: {label} must be an integer")
            elif not 0 <= register < MAX_REGISTERS:
                errors.append(f"{prefix}: {label} register {register} is outside 0..{MAX_REGISTERS-1}")
    return errors


def load_puzzles(path: str | Path) -> dict[str, Puzzle]:
    """Load official puzzles.csv. Expected columns: id, starting_values, targets, value_limit, registers."""
    puzzles: dict[str, Puzzle] = {}
    required = {"id", "starting_values", "targets", "value_limit", "registers"}
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"puzzles file must contain columns: {sorted(required)}")
        for line_no, row in enumerate(reader, start=2):
            try:
                seeds = json.loads(row["starting_values"])
                targets = json.loads(row["targets"])
                puzzle = Puzzle(
                    puzzle_id=row["id"],
                    starting_values=tuple(seeds),
                    targets=tuple(targets),
                    value_limit=int(row["value_limit"]),
                    registers=int(row["registers"]),
                )
            except Exception as exc:
                raise ValueError(f"invalid puzzle row {line_no}: {exc}") from exc
            if puzzle.puzzle_id in puzzles:
                raise ValueError(f"duplicate puzzle id in puzzles file: {puzzle.puzzle_id}")
            if not 1 <= puzzle.registers <= MAX_REGISTERS:
                raise ValueError(f"{puzzle.puzzle_id}: invalid register count")
            if not 1 <= len(puzzle.starting_values) <= puzzle.registers:
                raise ValueError(f"{puzzle.puzzle_id}: invalid starting values count")
            if not 1 <= puzzle.value_limit <= 10**18:
                raise ValueError(f"{puzzle.puzzle_id}: invalid value_limit")
            for value in (*puzzle.starting_values, *puzzle.targets):
                if type(value) is not int or not 1 <= value <= puzzle.value_limit:
                    raise ValueError(f"{puzzle.puzzle_id}: seed/target must be positive integer <= value_limit")
            puzzles[puzzle.puzzle_id] = puzzle
    return puzzles


def replay_program(program: list[list[Any]], puzzle: Puzzle) -> dict[str, Any]:
    """Execute a program against one puzzle and check legal arithmetic and target coverage."""
    errors = validate_program_structure(program)
    if errors:
        return {"valid": False, "errors": errors, "instructions_executed": 0, "targets_covered": 0}
    registers: list[int | None] = [None] * puzzle.registers
    for index, value in enumerate(puzzle.starting_values):
        registers[index] = value
    seen_values = set(puzzle.starting_values)
    instructions_executed = 0
    for step, (operator, source_a, source_b, destination) in enumerate(program, start=1):
        if any(register >= puzzle.registers for register in (source_a, source_b, destination)):
            errors.append(f"step {step}: register index exceeds puzzle register count")
            break
        a = registers[source_a]
        b = registers[source_b]
        if a is None or b is None:
            missing = [f"r{r}" for r, value in ((source_a, a), (source_b, b)) if value is None]
            errors.append(f"step {step}: read from undefined register(s): {', '.join(missing)}")
            break
        try:
            if operator == "+":
                result = a + b
            elif operator == "-":
                result = a - b
                if result <= 0:
                    raise ArithmeticError("subtraction result must be positive")
            elif operator == "*":
                result = a * b
            else:
                if b == 0 or a % b != 0:
                    raise ArithmeticError("division must be exact")
                result = a // b
            if result <= 0:
                raise ArithmeticError("result must be positive")
            if result > puzzle.value_limit:
                raise ArithmeticError(f"result exceeds value_limit ({puzzle.value_limit})")
        except ArithmeticError as exc:
            errors.append(f"step {step}: {exc}")
            break
        # Read-before-write semantics: a and b were captured before destination is overwritten.
        registers[destination] = result
        seen_values.add(result)
        instructions_executed += 1
    if not errors:
        missing_targets = sorted(set(puzzle.targets) - seen_values)
        if missing_targets:
            errors.append(f"targets not generated: {missing_targets[:20]}" + (" ..." if len(missing_targets) > 20 else ""))
    covered = len(set(puzzle.targets) & seen_values)
    return {
        "valid": not errors,
        "errors": errors,
        "instructions_executed": instructions_executed,
        "targets_covered": covered,
        "target_count": len(set(puzzle.targets)),
    }
