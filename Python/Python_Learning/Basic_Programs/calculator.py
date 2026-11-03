#from Mymodules.arithcalc import add, sub, mul

from Mypack.arithcalc import *

n1 = int(input("Enter first number: "))
n2 = int(input("Enter second number: "))

sum = add(n1, n2)
print(f"The sum is: {sum}")

diff = sub(n1, n2)
print(f"The difference is: {diff}")

prod = mul(n1, n2)
print(f"The product is: {prod}")


#from Mymodules.sqrectcalc import area_of_rectangle, perimeter_of_rectangle

from Mypack.sqrectcalc import area_of_rectangle, perimeter_of_rectangle

len = int(input("Enter length: "))
br = int(input("Enter breadth: "))

area = area_of_rectangle(side1=len, side2=br)
print(f"The area of rectangle is: {area}")

cir = perimeter_of_rectangle(side1=len, side2=br)
print(f"The perimeter of rectangle is: {cir}")


#from Mymodules.sqrectcalc import area_of_square, perimeter_of_square

from Mypack.sqrectcalc import area_of_square, perimeter_of_square

a = int(input("Enter side: "))

area_square = area_of_square(side=a)
print(f"The area of square is: {area_square}")

cir_square = perimeter_of_square(side=a)
print(f"The perimeter of square is: {cir_square}")
