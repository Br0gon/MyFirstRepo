import random

MIN_LENGTH = 16
MAX_LENGTH = 20

length = random.randint(MIN_LENGTH, MAX_LENGTH)

for i in range (5):
    curr_char = chr(random.randint(33, 94))
    password = curr_char
    for i in range(1, length - 1):
        password += chr(random.randint(33, 94))
    print (password)

