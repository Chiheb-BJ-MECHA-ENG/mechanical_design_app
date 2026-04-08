# MechaWorks Developer Guide

## Module Development Contract
Every active module must implement `BaseModule` from `engine.core.base_module`:
- `validate_inputs(inputs)` — raises `ValueError` on invalid input
- `calculate(inputs)` → `CalculationResult`
- `get_checks(result)` → `List[CheckResult]`
- `get_formula_log(result)` → `List[str]`

## Data Flow
`UI → api/dispatcher.dispatch(call) → module.calculate(inputs) → CalculationResult → UI`

## Directory Guide
| Directory | Purpose |
|---|---|
| `api/` | Dispatcher, registry, schema |
| `app/` | All PySide6 UI code |
| `engine/` | Shared calculation services |
| `modules/` | Domain calculation modules |
| `data/` | Reference data (CSV, JSON) |
| `validation/` | Input validation and Pydantic models |
| `session/` | Project and session management |
| `reporting/` | Report generation and export |
| `tests/` | pytest test suite |
