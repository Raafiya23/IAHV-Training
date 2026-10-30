def calculate_total(mark1, mark2, mark3):
    total = mark1 + mark2 + mark3
    print(total)
    return total

def calculate_avg(mark1, mark2, mark3):
    avg = calculate_total(mark1, mark2, mark3) /3
    print(avg)
    return avg

#driver code
rollno = int(input("Enter your roll no: "))
sname = input("Enter your name: ")
m1 = int(input("Enter M1: "))
m2 = int(input("Enter M2: "))
m3 = int(input("Enter M3: "))

#Keyword argumnets: total_marks = calculate_total(mark2=m2, mark3=m3, mark1=m1)
total_marks = calculate_total(m1, m2, m3)
avg_marks = calculate_avg(m1, m2, m3)

print(f'Roll No: {rollno} \nName: {sname} \nTotal Marks: {total_marks}')
print(f'Average Marks: {avg_marks}')
