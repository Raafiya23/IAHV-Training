import pytest
from src import calculator

@pytest.fixture
def initialize_data():
    num1=5
    num2=7
    exresult =  12
    yield num1, num2, exresult
    # num1=0,
    # num2=0


def test_addition(initialize_data):
    x, y, exr = initialize_data
    res = calculator.addition(x, y)
    assert res == exr, "Addition failed"