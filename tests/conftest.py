"""Permite importar os módulos de src/ nos testes (pytest a partir da raiz)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
