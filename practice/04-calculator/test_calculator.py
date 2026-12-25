import pytest
from calculator import Calculator


@pytest.fixture
def calc():
    return Calculator()


@pytest.mark.parametrize('a,b,expected', [
    (8, 3, 11), (0, 0, 0), (-2, 1, -1), (-5, -8, -13),
    (10**40, 10**40, 2 * 10**40), (0.1, 0.2, 0.3)
])
def test_add(calc, a, b, expected):
    # Arrange: фикстура и аргументы параметризации.
    actual = calc.add(a, b)  # Act
    assert actual == pytest.approx(expected) if isinstance(expected, float) else actual == expected


@pytest.mark.parametrize('a,b,expected', [(4, 9, -5), (7, -2, 9), (0, 0, 0), (3.4, .2, 3.2)])
def test_subtract(calc, a, b, expected):
    actual = calc.subtract(a, b)
    assert actual == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize('a,b,expected', [(3, 4, 12), (-3, -6, 18), (0, 10**9, 0), (-4, .5, -2)])
def test_multiply(calc, a, b, expected):
    actual = calc.multiply(a, b)
    assert actual == pytest.approx(expected)


@pytest.mark.parametrize('a,b,expected', [(9, 3, 3), (0, 7, 0), (-1, 3, -1/3), (0.9, 0.3, 3)])
def test_divide(calc, a, b, expected):
    actual = calc.divide(a, b)
    assert actual == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize('denominator', [0, 0.0, -0.0])
def test_zero(calc, denominator):
    with pytest.raises(ValueError, match="Деление на ноль"):
        calc.divide(1, denominator)

