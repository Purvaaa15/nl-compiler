"""
templates/js_templates.py — All JavaScript code templates
"""

JS_TEMPLATES = {

    "factorial": '''\
function factorial(n) {
    if (n === 0) return 1;
    return n * factorial(n - 1);
}

const n = parseInt(prompt("Enter a number:"));
console.log(`Factorial of ${n} is ${factorial(n)}`);
''',

    "fibonacci": '''\
function fibonacci(n) {
    const series = [];
    let a = 0, b = 1;
    for (let i = 0; i < n; i++) {
        series.push(a);
        [a, b] = [b, a + b];
    }
    return series;
}

const n = parseInt(prompt("How many terms?"));
console.log("Fibonacci series:", fibonacci(n).join(", "));
''',

    "prime": '''\
function isPrime(n) {
    if (n < 2) return false;
    for (let i = 2; i <= Math.sqrt(n); i++) {
        if (n % i === 0) return false;
    }
    return true;
}

const n = parseInt(prompt("Enter a number:"));
console.log(`${n} is ${isPrime(n) ? "" : "NOT "}a prime number`);
''',

    "palindrome": '''\
function isPalindrome(s) {
    const clean = s.toLowerCase().replace(/\\s/g, "");
    return clean === clean.split("").reverse().join("");
}

const s = prompt("Enter a string:");
console.log(`'${s}' ${isPalindrome(s) ? "IS" : "is NOT"} a palindrome`);
''',

    "reverse": '''\
const s = prompt("Enter a string:");
const reversed = s.split("").reverse().join("");
console.log(`Reversed: ${reversed}`);
''',

    "sort": '''\
const input = prompt("Enter numbers separated by spaces:");
const numbers = input.split(" ").map(Number);
const ascending  = [...numbers].sort((a, b) => a - b);
const descending = [...numbers].sort((a, b) => b - a);
console.log("Ascending :", ascending.join(", "));
console.log("Descending:", descending.join(", "));
''',

    "vowels": '''\
function countVowels(s) {
    return (s.match(/[aeiou]/gi) || []).length;
}

const s = prompt("Enter a string:");
console.log(`Vowels in '${s}' = ${countVowels(s)}`);
''',

    "even_odd": '''\
const n = parseInt(prompt("Enter a number:"));
console.log(`${n} is ${n % 2 === 0 ? "EVEN" : "ODD"}`);
''',

    "binary": '''\
const n = parseInt(prompt("Enter a decimal number:"));
console.log(`Binary : ${n.toString(2)}`);
console.log(`Octal  : ${n.toString(8)}`);
console.log(`Hex    : ${n.toString(16).toUpperCase()}`);
''',

    "add_sub": '''\
const a = parseFloat(prompt("Enter first number:"));
const b = parseFloat(prompt("Enter second number:"));
console.log(`${a} + ${b} = ${a + b}`);
console.log(`${a} - ${b} = ${a - b}`);
''',

    "multiply_div": '''\
const a = parseFloat(prompt("Enter first number:"));
const b = parseFloat(prompt("Enter second number:"));
console.log(`${a} × ${b} = ${a * b}`);
if (b !== 0) console.log(`${a} ÷ ${b} = ${(a/b).toFixed(4)}`);
else console.log("Division by zero undefined.");
''',

    "modulo": '''\
const a = parseInt(prompt("Enter dividend:"));
const b = parseInt(prompt("Enter divisor:"));
if (b !== 0) console.log(`${a} mod ${b} = ${a % b}`);
else console.log("Modulo by zero undefined.");
''',

    "swap": '''\
let a = parseInt(prompt("Enter first number:"));
let b = parseInt(prompt("Enter second number:"));
console.log(`Before: a=${a}, b=${b}`);
[a, b] = [b, a];
console.log(`After : a=${a}, b=${b}`);
''',

    "hypotenuse": '''\
const a = parseFloat(prompt("Enter side a:"));
const b = parseFloat(prompt("Enter side b:"));
console.log(`Hypotenuse = ${Math.sqrt(a*a + b*b).toFixed(4)}`);
''',

    "leap_year": '''\
const y = parseInt(prompt("Enter a year:"));
const isLeap = (y%4===0 && y%100!==0) || y%400===0;
console.log(`${y} ${isLeap ? "IS" : "is NOT"} a leap year`);
''',

    "temp_convert": '''\
const c = parseFloat(prompt("Enter temperature in Celsius:"));
const f = (c * 9/5) + 32;
console.log(`${c}°C = ${f.toFixed(2)}°F`);
''',

    "digit_sum": '''\
const n = prompt("Enter a number:");
const sum = n.split("").filter(d => d !== "-")
             .reduce((acc, d) => acc + parseInt(d), 0);
console.log(`Sum of digits of ${n} = ${sum}`);
''',

    "perfect_number": '''\
const n = parseInt(prompt("Enter a number:"));
let sum = 0;
for (let i = 1; i < n; i++) if (n % i === 0) sum += i;
console.log(`${n} ${sum === n ? "IS" : "is NOT"} a perfect number`);
''',

    "default": '''\
// ⚠ Could not fully parse your instruction.
// Supported: factorial, fibonacci, prime, palindrome,
//            reverse, sort, vowels, even_odd, binary
console.log("Please rephrase with a known operation.");
''',
}