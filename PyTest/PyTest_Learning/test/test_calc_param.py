from src import calculator
import pytest

@pytest.mark.parametrize("num1, num2, exresult",
                         [
                             (10, 5, 15),
                             (0,7,7),
                             (-9,-5,-14),
                             (12,-7,5)
                         ])

def test_addition(num1, num2, exresult):
     res = calculator.addition(a=num1, b=num2)
     assert res == exresult, "Addition failed"

@pytest.mark.parametrize("num1, num2, exresult",
                         [
                             (10, 5, 5),
                             (0,7,-7),
                             (-9,-5,-4),
                             (12,-7,19)
                         ])

def test_subtraction(num1, num2, exresult):
    res = calculator.subtraction(a=num1, b=num2)
    assert res == exresult, "Subtraction failed"

