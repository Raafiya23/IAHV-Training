import json

dict={
    "Apple":30,
    "Orange":50,
    "Mango":100
}

##Adding a new product
dict["Grape"] = 40
print(dict["Apple"])

##Displaying dict
for pdt, qty in dict.items():
    print(f"{pdt} ---- {qty} units")

json_string = json.dumps(dict)
print(json_string)
print(type(json_string))
