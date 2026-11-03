def writefile():
    with open('emp.txt','w') as e:
        e.write("Empid, Name, Ph \n")
        e.write("101, Alice, 9876345 \n")
        e.write("102, Bob, 9876325 \n")
        e.write("103, Carol, 987654 \n")
        e.close()
    print("File created and written")


def readfile():
    with open('emp.txt','r') as f:
        print(f.readlines())
    print("File is read")

writefile()
readfile()
