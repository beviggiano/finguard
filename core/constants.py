"""Shared constants for FinGuard deterministic rules."""

MIN_EMERGENCY_RESERVE_MONTHS = 3.0
MIN_SAVINGS_RATE = 0.10
MAX_DEBT_RATIO = 0.30
MAX_ESSENTIAL_EXPENSE_RATIO = 0.60
NO_FIXED_EXPENSE_COVERAGE_MONTHS = 999.0

BUDGET_503020_REFERENCE = {
    "essential": 0.50,
    "lifestyle": 0.30,
    "financial_priorities": 0.20,
}

FINANCIAL_SCORE_CLASSES = {
    "critical": (0, 39, "crítico"),
    "attention": (40, 59, "atenção"),
    "reasonable": (60, 79, "razoável"),
    "healthy": (80, 100, "saudável"),
}
