import pytest

from app.grades import average, bonus_marks, gpa, is_pass, letter_grade


@pytest.mark.parametrize(
    "marks, expected",
    [
        (100, "A"),
        (85, "A"),
        (84.9, "B"),
        (70, "B"),
        (60, "C"),
        (50, "D"),
        (49, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(marks, expected):
    assert letter_grade(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101])
def test_letter_grade_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        letter_grade(bad)


def test_average():
    assert average([80, 90, 70]) == 80.0


def test_average_empty_list():
    with pytest.raises(ValueError):
        average([])


def test_gpa_weighted_by_credit_hours():
    assert gpa([(90, 3), (65, 1)]) == 3.5


def test_gpa_rounds_to_two_decimals():
    assert gpa([(90, 1), (90, 1), (65, 1)]) == 3.33


def test_gpa_uses_b_grade_points():
    assert gpa([(80, 1)]) == 3.0


def test_gpa_zero_credits():
    with pytest.raises(ValueError):
        gpa([])


@pytest.mark.parametrize("marks", [49.9])
def test_is_pass_below_boundary(marks):
    assert is_pass(marks) is False


@pytest.mark.parametrize("marks", [50, 100])
def test_is_pass_at_and_above_boundary(marks):
    assert is_pass(marks) is True


@pytest.mark.parametrize("bad", [-0.1, 100.1])
def test_is_pass_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        is_pass(bad)


def test_bonus_marks():
    assert bonus_marks(90, "2+3") == 95


def test_bonus_marks_supports_basic_arithmetic():
    assert bonus_marks(10, "5-2") == 13
    assert bonus_marks(10, "5*2") == 20
    assert bonus_marks(10, "8/2") == 14


def test_bonus_marks_rejects_code():
    with pytest.raises(ValueError):
        bonus_marks(90, "__import__('os').system('echo unsafe')")


def test_bonus_marks_rejects_division_by_zero():
    with pytest.raises(ValueError):
        bonus_marks(90, "2/0")


def test_bonus_marks_rejects_non_finite_result():
    expression = "1" + "0" * 400 + "+1"
    with pytest.raises(ValueError):
        bonus_marks(0, expression)
