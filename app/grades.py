"""Student grade utilities used in Lab 9."""

import math
import re


GRADE_POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}


def letter_grade(marks: float) -> str:
    """Convert marks (0-100) to a letter grade."""
    if not 0 <= marks <= 100:
        raise ValueError("marks must be between 0 and 100")
    if marks >= 85:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


def average(marks_list: list[float]) -> float:
    """Average of a non-empty list, rounded to 2 decimals."""
    if not marks_list:
        raise ValueError("marks_list must not be empty")
    return round(sum(marks_list) / len(marks_list), 2)


def gpa(courses: list[tuple[float, int]]) -> float:
    """courses = [(marks, credit_hours), ...]"""
    total_credits = sum(ch for _, ch in courses)
    if total_credits == 0:
        raise ValueError("total credit hours must be > 0")
    points = sum(GRADE_POINTS[letter_grade(m)] * ch for m, ch in courses)
    return round(points / total_credits, 2)


def is_pass(marks: float) -> bool:
    """Return True when marks are valid and at least 50."""
    if not 0 <= marks <= 100:
        raise ValueError("marks must be between 0 and 100")
    return marks >= 50


def bonus_marks(marks: float, bonus_expr: str) -> float:
    """Add bonus marks described by a simple expression, such as '2+3'."""
    match = re.fullmatch(
        r"\s*(\d+(?:\.\d+)?)\s*([+*/-])\s*(\d+(?:\.\d+)?)\s*",
        bonus_expr,
    )
    if not match:
        raise ValueError("bonus_expr must contain two numbers and one arithmetic operator")

    left, operation, right = match.groups()
    left_value, right_value = float(left), float(right)
    if operation == "+":
        extra = left_value + right_value
    elif operation == "-":
        extra = left_value - right_value
    elif operation == "*":
        extra = left_value * right_value
    else:
        if right_value == 0:
            raise ValueError("bonus expression cannot divide by zero")
        extra = left_value / right_value
    if not math.isfinite(extra):
        raise ValueError("bonus expression must produce a finite number")
    return min(100, marks + extra)
