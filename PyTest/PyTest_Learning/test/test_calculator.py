from src import calculator

def test_addition():
     res = calculator.addition(a=10, b=5)
     assert res == 15, "Addition failed"

def test_subtraction():
     res = calculator.subtraction(a=10, b=5)
     assert res == 5, "Subtraction failed"

def test_multiplication():
     res = calculator.multiplication(a=10, b=5)
     assert res == 50, "Multiplication failed"

def test_division():
     res = calculator.division(a=10, b=5)
     assert res == 2.0, "Division failed"