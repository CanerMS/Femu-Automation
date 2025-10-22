# Practise parametric functions

def user_information(**informations):
    for key, value in informations.items():
        print(f"{key}: {value}")

user_information(name = "Caner", age = 30, city = "Istanbul")

def sum_numbers(*numbers):
    total = 0
    for number in numbers:
        total += number
    return total

print(sum_numbers(1, 2, 3, 4, 5))

def order_pizza(name_surname, address, *toppings, size="Medium", crust_type="Thin Crust", **extra_instructions):
    print(f"Order for {name_surname}:")
    print(f"Address: {address}")
    print(f"Size: {size}")
    print(f"Crust Type: {crust_type}")
    print("Toppings:")
    for topping in toppings:
        print(f" - {topping}")
    if extra_instructions:
        print("Extra Instructions:")
        for key, value in extra_instructions.items():
            print(f" - {key}: {value}")

order_pizza(
    "Caner Cam",
    "123 Main St, Istanbul",
    "Pepperoni",
    "Mushrooms",
    "Onions",
    size="Large",
    crust_type="Stuffed Crust",
    delivery_time="ASAP",
    contact_number="555-1234"
)
