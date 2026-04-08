# MechaWorks Platform

**Modular Mechanical & Structural Engineering Desktop Platform**

## Overview
MechaWorks Platform is a PySide6 desktop application providing 100+ calculation modules
across structural, pressure, mechanical, lifting, fatigue, thermal, and dynamics engineering domains.

## Quick Start
```bash
pip install -r requirements.txt
python main.py
```

## Architecture
```
UI (app/) → api/dispatcher → modules/ → engine/ → result_model → UI
```
- All module metadata lives in `api/module_registry.py`
- The sidebar is built dynamically from the registry
- No module imports another module

## Adding a New Module
1. Create the file under `modules/<domain>/<category>/<name>.py`
2. Inherit `engine.core.base_module.BaseModule`
3. Register it in `api/module_registry.py`
4. Set `status="active"` to enable routing

## Technology Stack
- Python 3.11+ · PySide6 · Pydantic v2 · pint · SymPy · NumPy · pandas
