# from arithcalc import add, sub, mul
#
# n1 = int(input("Enter first number: "))
# n2 = int(input("Enter second number: "))
#
# sum = add(n1, n2)
# print(f"The sum is: {sum}")
#
# diff = sub(n1, n2)
# print(f"The difference is: {diff}")
#
# prod = mul(n1, n2)
# print(f"The product is: {prod}")


from sqrectcalc import area_of_rectangle, perimeter_of_rectangle

len = int(input("Enter length: "))
br = int(input("Enter breadth: "))

area = area_of_rectangle(side1=len, side2=br)
print(f"The area of rectangle is: {area}")

cir = perimeter_of_rectangle(side1=len, side2=br)
print(f"The perimeter of rectangle is: {cir}")


from sqrectcalc import area_of_square, perimeter_of_square

a = int(input("Enter side: "))

area_square = area_of_square(side=a)
print(f"The area of square is: {area_square}")

cir_square = perimeter_of_square(side=a)
print(f"The perimeter of square is: {cir_square}")


from sqrectcalc import area_of_circle, perimeter_of_circle

rad = int(input("Enter radius: "))

ar = area_of_circle(radius=rad)
print(f"The area of circle is: {ar}")

cir_circle = perimeter_of_circle(radius=rad)
print(f"The perimeter of circle is: {cir_circle}")
