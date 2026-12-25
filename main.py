import random
import string

length = int(input("How long should the password be? "))
chars = string.ascii_letters + string.digits + "!@#$%"

password = "".join(random.choice(chars) for _ in range(length))
print(f"\nGenerated: {password}")