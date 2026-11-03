import pandas as pd

numbers = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
pser = pd.Series(numbers)
print(pser)

fruits = ['apple', 'banana', 'mango']
pserfr = pd.Series(fruits)
print(pserfr)

print(f'4th elmt: {pser[4]}')
print(f'2nd elmt: {pserfr[2]}')