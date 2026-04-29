"""
plugins/lang_java.py — Java language output plugin

This is a complete example of how to write a plugin.
Copy this file, rename it lang_yourname.py, and implement your language.
"""

from .plugin_base import LanguagePlugin
from parser.parser import Intent


class JavaPlugin(LanguagePlugin):

    @property
    def language_id(self) -> str:
        return "java"

    @property
    def language_name(self) -> str:
        return "Java"

    @property
    def file_extension(self) -> str:
        return "java"

    @property
    def version(self) -> str:
        return "1.0.0"

    def supported_actions(self) -> list[str]:
        return [
            "factorial", "fibonacci", "prime", "palindrome",
            "reverse", "sum", "sort", "vowels", "even_odd",
            "binary", "power", "average", "max_min",
        ]

    def generate(self, intent: Intent) -> str:
        action   = intent.action or "default"
        template = self._get_template(action)
        header   = self.make_header(intent)
        return header + "\n\n" + template.strip()

    def _get_template(self, action: str) -> str:
        templates = {

            "factorial": '''\
import java.util.Scanner;

public class Factorial {
    static int factorial(int n) {
        if (n == 0) return 1;
        return n * factorial(n - 1);
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a number: ");
        int n = sc.nextInt();
        System.out.println("Factorial of " + n + " is " + factorial(n));
    }
}''',

            "fibonacci": '''\
import java.util.Scanner;

public class Fibonacci {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("How many terms? ");
        int n = sc.nextInt();
        int a = 0, b = 1;
        System.out.print("Fibonacci: ");
        for (int i = 0; i < n; i++) {
            System.out.print(a + " ");
            int temp = a + b;
            a = b;
            b = temp;
        }
        System.out.println();
    }
}''',

            "prime": '''\
import java.util.Scanner;

public class PrimeCheck {
    static boolean isPrime(int n) {
        if (n < 2) return false;
        for (int i = 2; i <= Math.sqrt(n); i++)
            if (n % i == 0) return false;
        return true;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a number: ");
        int n = sc.nextInt();
        System.out.println(n + (isPrime(n) ? " is prime" : " is NOT prime"));
    }
}''',

            "palindrome": '''\
import java.util.Scanner;

public class Palindrome {
    static boolean isPalindrome(String s) {
        String rev = new StringBuilder(s).reverse().toString();
        return s.equals(rev);
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a string: ");
        String s = sc.next();
        System.out.println(s + (isPalindrome(s) ? " IS" : " is NOT") + " a palindrome");
    }
}''',

            "reverse": '''\
import java.util.Scanner;

public class ReverseString {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a string: ");
        String s = sc.next();
        String rev = new StringBuilder(s).reverse().toString();
        System.out.println("Reversed: " + rev);
    }
}''',

            "sort": '''\
import java.util.Arrays;
import java.util.Scanner;

public class SortArray {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("How many numbers? ");
        int n = sc.nextInt();
        int[] arr = new int[n];
        for (int i = 0; i < n; i++) arr[i] = sc.nextInt();
        Arrays.sort(arr);
        System.out.println("Sorted: " + Arrays.toString(arr));
    }
}''',

            "even_odd": '''\
import java.util.Scanner;

public class EvenOdd {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a number: ");
        int n = sc.nextInt();
        System.out.println(n + " is " + (n % 2 == 0 ? "EVEN" : "ODD"));
    }
}''',

            "binary": '''\
import java.util.Scanner;

public class Binary {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a decimal number: ");
        int n = sc.nextInt();
        System.out.println("Binary : " + Integer.toBinaryString(n));
        System.out.println("Octal  : " + Integer.toOctalString(n));
        System.out.println("Hex    : " + Integer.toHexString(n).toUpperCase());
    }
}''',

            "vowels": '''\
import java.util.Scanner;

public class CountVowels {
    static int countVowels(String s) {
        int count = 0;
        for (char c : s.toLowerCase().toCharArray())
            if ("aeiou".indexOf(c) >= 0) count++;
        return count;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a string: ");
        String s = sc.next();
        System.out.println("Vowel count = " + countVowels(s));
    }
}''',

            "power": '''\
import java.util.Scanner;

public class Power {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter base     : "); int base = sc.nextInt();
        System.out.print("Enter exponent : "); int exp  = sc.nextInt();
        System.out.println(base + " ^ " + exp + " = " + (int)Math.pow(base, exp));
    }
}''',

            "sum": '''\
import java.util.Scanner;

public class SumList {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("How many numbers? ");
        int n = sc.nextInt();
        int sum = 0;
        for (int i = 0; i < n; i++) sum += sc.nextInt();
        System.out.println("Sum = " + sum);
    }
}''',

            "average": '''\
import java.util.Scanner;

public class Average {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("How many numbers? ");
        int n = sc.nextInt();
        double sum = 0;
        for (int i = 0; i < n; i++) sum += sc.nextDouble();
        System.out.printf("Average = %.2f%n", sum / n);
    }
}''',

            "max_min": '''\
import java.util.Scanner;

public class MaxMin {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("How many numbers? ");
        int n = sc.nextInt();
        int max = Integer.MIN_VALUE, min = Integer.MAX_VALUE;
        for (int i = 0; i < n; i++) {
            int x = sc.nextInt();
            if (x > max) max = x;
            if (x < min) min = x;
        }
        System.out.println("Maximum : " + max);
        System.out.println("Minimum : " + min);
    }
}''',

        }
        return templates.get(action, self._default())

    def _default(self) -> str:
        return '''\
public class Unknown {
    public static void main(String[] args) {
        System.out.println("Operation not supported yet.");
    }
}'''