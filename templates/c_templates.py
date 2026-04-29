"""
templates/c_templates.py — All C code templates
"""

C_TEMPLATES = {

    "factorial": '''\
#include <stdio.h>

int factorial(int n) {
    if (n == 0) return 1;
    return n * factorial(n - 1);
}

int main() {
    int n;
    printf("Enter a number: ");
    scanf("%d", &n);
    printf("Factorial of %d is %d\\n", n, factorial(n));
    return 0;
}
''',

    "fibonacci": '''\
#include <stdio.h>

void fibonacci(int n) {
    int a = 0, b = 1, temp;
    printf("Fibonacci series: ");
    for (int i = 0; i < n; i++) {
        printf("%d ", a);
        temp = a + b;
        a = b;
        b = temp;
    }
    printf("\\n");
}

int main() {
    int n;
    printf("How many terms? ");
    scanf("%d", &n);
    fibonacci(n);
    return 0;
}
''',

    "prime": '''\
#include <stdio.h>
#include <math.h>

int is_prime(int n) {
    if (n < 2) return 0;
    for (int i = 2; i <= (int)sqrt(n); i++) {
        if (n % i == 0) return 0;
    }
    return 1;
}

int main() {
    int n;
    printf("Enter a number: ");
    scanf("%d", &n);
    if (is_prime(n))
        printf("%d is a prime number\\n", n);
    else
        printf("%d is NOT a prime number\\n", n);
    return 0;
}
''',

    "palindrome": '''\
#include <stdio.h>
#include <string.h>

int is_palindrome(char s[]) {
    int len = strlen(s);
    for (int i = 0; i < len / 2; i++) {
        if (s[i] != s[len - 1 - i]) return 0;
    }
    return 1;
}

int main() {
    char s[256];
    printf("Enter a string: ");
    scanf("%s", s);
    if (is_palindrome(s))
        printf("'%s' IS a palindrome\\n", s);
    else
        printf("'%s' is NOT a palindrome\\n", s);
    return 0;
}
''',

    "reverse": '''\
#include <stdio.h>
#include <string.h>

int main() {
    char s[256];
    printf("Enter a string: ");
    scanf("%s", s);
    int len = strlen(s);
    printf("Reversed: ");
    for (int i = len - 1; i >= 0; i--)
        printf("%c", s[i]);
    printf("\\n");
    return 0;
}
''',

    "sort": '''\
#include <stdio.h>

void bubble_sort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++)
        for (int j = 0; j < n - i - 1; j++)
            if (arr[j] > arr[j+1]) {
                int tmp = arr[j];
                arr[j] = arr[j+1];
                arr[j+1] = tmp;
            }
}

int main() {
    int n;
    printf("How many numbers? ");
    scanf("%d", &n);
    int arr[n];
    printf("Enter %d numbers: ", n);
    for (int i = 0; i < n; i++) scanf("%d", &arr[i]);
    bubble_sort(arr, n);
    printf("Sorted: ");
    for (int i = 0; i < n; i++) printf("%d ", arr[i]);
    printf("\\n");
    return 0;
}
''',

    "vowels": '''\
#include <stdio.h>
#include <string.h>
#include <ctype.h>

int count_vowels(char s[]) {
    int count = 0;
    for (int i = 0; i < strlen(s); i++)
        if (strchr("aeiouAEIOU", s[i])) count++;
    return count;
}

int main() {
    char s[256];
    printf("Enter a string: ");
    scanf("%s", s);
    printf("Vowel count = %d\\n", count_vowels(s));
    return 0;
}
''',

    "even_odd": '''\
#include <stdio.h>

int main() {
    int n;
    printf("Enter a number: ");
    scanf("%d", &n);
    if (n % 2 == 0)
        printf("%d is EVEN\\n", n);
    else
        printf("%d is ODD\\n", n);
    return 0;
}
''',

    "binary": '''\
#include <stdio.h>

void to_binary(int n) {
    if (n == 0) { printf("0"); return; }
    int bits[32], i = 0;
    while (n > 0) { bits[i++] = n % 2; n /= 2; }
    for (int j = i - 1; j >= 0; j--) printf("%d", bits[j]);
}

int main() {
    int n;
    printf("Enter a decimal number: ");
    scanf("%d", &n);
    printf("Binary: ");
    to_binary(n);
    printf("\\n");
    return 0;
}
''',

    "power": '''\
#include <stdio.h>
#include <math.h>

int main() {
    double base, exp;
    printf("Enter base     : "); scanf("%lf", &base);
    printf("Enter exponent : "); scanf("%lf", &exp);
    printf("%.0f ^ %.0f = %.0f\\n", base, exp, pow(base, exp));
    return 0;
}
''',

"add_sub": '''\
#include <stdio.h>
int main() {
    float a, b;
    printf("Enter first number : "); scanf("%f", &a);
    printf("Enter second number: "); scanf("%f", &b);
    printf("%.2f + %.2f = %.2f\\n", a, b, a+b);
    printf("%.2f - %.2f = %.2f\\n", a, b, a-b);
    return 0;
}
''',

    "multiply_div": '''\
#include <stdio.h>
int main() {
    float a, b;
    printf("Enter first number : "); scanf("%f", &a);
    printf("Enter second number: "); scanf("%f", &b);
    printf("%.2f x %.2f = %.2f\\n", a, b, a*b);
    if (b != 0)
        printf("%.2f / %.2f = %.4f\\n", a, b, a/b);
    else
        printf("Division by zero undefined.\\n");
    return 0;
}
''',

    "modulo": '''\
#include <stdio.h>
int main() {
    int a, b;
    printf("Enter dividend: "); scanf("%d", &a);
    printf("Enter divisor : "); scanf("%d", &b);
    if (b != 0)
        printf("%d mod %d = %d\\n", a, b, a%b);
    else
        printf("Modulo by zero undefined.\\n");
    return 0;
}
''',

    "hypotenuse": '''\
#include <stdio.h>
#include <math.h>
int main() {
    float a, b;
    printf("Enter side a: "); scanf("%f", &a);
    printf("Enter side b: "); scanf("%f", &b);
    printf("Hypotenuse = %.4f\\n", sqrt(a*a + b*b));
    return 0;
}
''',

    "swap": '''\
#include <stdio.h>
int main() {
    int a, b, temp;
    printf("Enter first number : "); scanf("%d", &a);
    printf("Enter second number: "); scanf("%d", &b);
    printf("Before: a=%d, b=%d\\n", a, b);
    temp=a; a=b; b=temp;
    printf("After : a=%d, b=%d\\n", a, b);
    return 0;
}
''',

    "leap_year": '''\
#include <stdio.h>
int main() {
    int y;
    printf("Enter a year: "); scanf("%d", &y);
    if ((y%4==0 && y%100!=0) || y%400==0)
        printf("%d IS a leap year\\n", y);
    else
        printf("%d is NOT a leap year\\n", y);
    return 0;
}
''',

    "temp_convert": '''\
#include <stdio.h>
int main() {
    float c, f;
    printf("Enter Celsius: "); scanf("%f", &c);
    f = (c * 9.0/5.0) + 32;
    printf("%.2f C = %.2f F\\n", c, f);
    return 0;
}
''',

    "digit_sum": '''\
#include <stdio.h>
int main() {
    int n, sum=0, temp;
    printf("Enter a number: "); scanf("%d", &n);
    temp = n < 0 ? -n : n;
    while (temp > 0) { sum += temp%10; temp /= 10; }
    printf("Sum of digits of %d = %d\\n", n, sum);
    return 0;
}
''',

    "perfect_number": '''\
#include <stdio.h>
int main() {
    int n, sum=0;
    printf("Enter a number: "); scanf("%d", &n);
    for (int i=1; i<n; i++) if (n%i==0) sum+=i;
    if (sum==n) printf("%d IS a perfect number\\n", n);
    else        printf("%d is NOT a perfect number\\n", n);
    return 0;
}
''',

    "default": '''\
/* Could not fully parse your instruction.
   Supported: factorial, fibonacci, prime, palindrome,
              reverse, sort, vowels, even_odd, binary, power */
#include <stdio.h>
int main() {
    printf("Please rephrase with a known operation.\\n");
    return 0;
}
''',
}