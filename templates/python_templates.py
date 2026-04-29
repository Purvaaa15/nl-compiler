"""
templates/python_templates.py — All Python code templates
Each key matches an action string from parser.py
"""

PYTHON_TEMPLATES = {

    "factorial": '''\
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)

n = int(input("Enter a number: "))
result = factorial(n)
print(f"Factorial of {n} is {result}")
''',

    "fibonacci": '''\
def fibonacci(n):
    a, b = 0, 1
    series = []
    for _ in range(n):
        series.append(a)
        a, b = b, a + b
    return series

n = int(input("How many terms of Fibonacci? "))
result = fibonacci(n)
print("Fibonacci series:", result)
''',

    "prime": '''\
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

n = int(input("Enter a number: "))
if is_prime(n):
    print(f"{n} is a prime number")
else:
    print(f"{n} is NOT a prime number")
''',

    "palindrome": '''\
def is_palindrome(s):
    cleaned = s.replace(" ", "").lower()
    return cleaned == cleaned[::-1]

s = input("Enter a string: ")
if is_palindrome(s):
    print(f"'{s}' IS a palindrome")
else:
    print(f"'{s}' is NOT a palindrome")
''',

    "reverse": '''\
def reverse_string(s):
    return s[::-1]

s = input("Enter a string: ")
print(f"Reversed: {reverse_string(s)}")
''',

    "sum": '''\
numbers = list(map(int, input("Enter numbers separated by spaces: ").split()))
total = sum(numbers)
print(f"Sum of {numbers} = {total}")
''',

    "average": '''\
numbers = list(map(float, input("Enter numbers separated by spaces: ").split()))
avg = sum(numbers) / len(numbers)
print(f"Average = {avg:.2f}")
''',

    "sort": '''\
numbers = list(map(int, input("Enter numbers separated by spaces: ").split()))
ascending  = sorted(numbers)
descending = sorted(numbers, reverse=True)
print(f"Ascending  : {ascending}")
print(f"Descending : {descending}")
''',

    "max_min": '''\
numbers = list(map(int, input("Enter numbers separated by spaces: ").split()))
print(f"Maximum : {max(numbers)}")
print(f"Minimum : {min(numbers)}")
''',

    "vowels": '''\
def count_vowels(s):
    return sum(1 for c in s.lower() if c in "aeiou")

s = input("Enter a string: ")
count = count_vowels(s)
print(f"Number of vowels in '{s}' = {count}")
''',

    "even_odd": '''\
n = int(input("Enter a number: "))
if n % 2 == 0:
    print(f"{n} is EVEN")
else:
    print(f"{n} is ODD")
''',

    "power": '''\
base = int(input("Enter the base: "))
exp  = int(input("Enter the exponent: "))
result = base ** exp
print(f"{base} ^ {exp} = {result}")
''',

    "binary": '''\
n = int(input("Enter a decimal number: "))
print(f"Binary of {n} = {bin(n)[2:]}")
print(f"Octal  of {n} = {oct(n)[2:]}")
print(f"Hex    of {n} = {hex(n)[2:].upper()}")
''',

    "lcm_gcd": '''\
import math

a = int(input("Enter first number : "))
b = int(input("Enter second number: "))
gcd_val = math.gcd(a, b)
lcm_val = abs(a * b) // gcd_val
print(f"GCD of {a} and {b} = {gcd_val}")
print(f"LCM of {a} and {b} = {lcm_val}")
''',

    "add_sub": '''\
a = float(input("Enter first number : "))
b = float(input("Enter second number: "))
print(f"{a} + {b} = {a + b}")
print(f"{a} - {b} = {a - b}")
''',

    "multiply_div": '''\
a = float(input("Enter first number : "))
b = float(input("Enter second number: "))
print(f"{a} × {b} = {a * b}")
if b != 0:
    print(f"{a} ÷ {b} = {a / b:.4f}")
else:
    print("Division by zero is undefined.")
''',

    "modulo": '''\
a = int(input("Enter dividend : "))
b = int(input("Enter divisor  : "))
if b != 0:
    print(f"{a} mod {b} = {a % b}")
else:
    print("Modulo by zero is undefined.")
''',

    "area": '''\
import math

print("Choose shape:")
print("  1. Circle")
print("  2. Rectangle")
print("  3. Triangle")
choice = int(input("Enter choice (1/2/3): "))

if choice == 1:
    r = float(input("Enter radius: "))
    print(f"Area of circle      = {math.pi * r * r:.4f}")
    print(f"Circumference       = {2 * math.pi * r:.4f}")
elif choice == 2:
    l = float(input("Enter length: "))
    w = float(input("Enter width : "))
    print(f"Area of rectangle   = {l * w:.4f}")
    print(f"Perimeter           = {2 * (l + w):.4f}")
elif choice == 3:
    b = float(input("Enter base  : "))
    h = float(input("Enter height: "))
    print(f"Area of triangle    = {0.5 * b * h:.4f}")
''',

    "perimeter": '''\
print("Choose shape:")
print("  1. Rectangle")
print("  2. Square")
print("  3. Triangle")
choice = int(input("Enter choice (1/2/3): "))

if choice == 1:
    l = float(input("Enter length: "))
    w = float(input("Enter width : "))
    print(f"Perimeter of rectangle = {2*(l+w):.4f}")
elif choice == 2:
    s = float(input("Enter side: "))
    print(f"Perimeter of square    = {4*s:.4f}")
elif choice == 3:
    a = float(input("Enter side a: "))
    b = float(input("Enter side b: "))
    c = float(input("Enter side c: "))
    print(f"Perimeter of triangle  = {a+b+c:.4f}")
''',

    "hypotenuse": '''\
import math

a = float(input("Enter side a (base)  : "))
b = float(input("Enter side b (height): "))
c = math.sqrt(a**2 + b**2)
print(f"Hypotenuse = √({a}² + {b}²) = {c:.4f}")
''',

    "temp_convert": '''\
print("Temperature Converter")
print("  1. Celsius → Fahrenheit")
print("  2. Fahrenheit → Celsius")
choice = int(input("Enter choice (1/2): "))

if choice == 1:
    c = float(input("Enter temperature in Celsius   : "))
    f = (c * 9/5) + 32
    print(f"{c}°C = {f:.2f}°F")
elif choice == 2:
    f = float(input("Enter temperature in Fahrenheit: "))
    c = (f - 32) * 5/9
    print(f"{f}°F = {c:.2f}°C")
''',

    "swap": '''\
a = int(input("Enter first number : "))
b = int(input("Enter second number: "))
print(f"Before swap: a = {a}, b = {b}")
a, b = b, a
print(f"After swap : a = {a}, b = {b}")
''',

    "leap_year": '''\
year = int(input("Enter a year: "))
if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
    print(f"{year} IS a leap year")
else:
    print(f"{year} is NOT a leap year")
''',

    "digit_sum": '''\
n = int(input("Enter a number: "))
original = n
digit_sum = sum(int(d) for d in str(abs(n)))
print(f"Sum of digits of {original} = {digit_sum}")
''',

    "strong_number": '''\
import math

def is_strong(n):
    return sum(math.factorial(int(d)) for d in str(n)) == n

n = int(input("Enter a number: "))
if is_strong(n):
    print(f"{n} IS a strong number")
else:
    print(f"{n} is NOT a strong number")
''',

    "perfect_number": '''\
def is_perfect(n):
    if n < 1:
        return False
    return sum(i for i in range(1, n) if n % i == 0) == n

n = int(input("Enter a number: "))
if is_perfect(n):
    print(f"{n} IS a perfect number")
else:
    print(f"{n} is NOT a perfect number")
''',

    # ── fallback ─────────────────────────────────────────────────────────────
    "default": '''\
# ⚠ Could not fully parse your instruction.
# Supported operations:
#   factorial, fibonacci, prime, palindrome,
#   reverse, sum, average, sort, max/min,
#   vowels, even/odd, power, binary, lcm/gcd
print("Please rephrase and mention a known operation.")
''',
}