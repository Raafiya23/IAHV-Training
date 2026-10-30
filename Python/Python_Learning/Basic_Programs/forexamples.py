# num = int(input("Enter a number: "))
#
# #print n natural no.s
# for i in range(1, num+1):
#     print(i, end="\t")
#
# #sum of natural numbers of odd no.s
# sum = 0
# for i in range(1, num+1, 2):
#     sum += i
#
# print(f'\nSum: {sum}')


#for in iterable
nums = [10, 20, 30, 40, 50]
print(f'\nType: {type(nums)}')

for elmt in nums:
    if elmt % 4 == 0:
        print(elmt, end=" ")

nums = (10, 20, 30, 40, 50)
print(f'\nType: {type(nums)}')

for elmt in nums:
    if elmt % 3 == 0:
        print(elmt, end=" ")

nums = {10, 20, 30, 40, 50}
print(f'\nType: {type(nums)}')

for elmt in nums:
    if elmt % 8 == 0:
        print(elmt, end=" ")
