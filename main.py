import os
from math import gcd, isqrt

# primes below 1000
SMALL = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227,
    229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307,
    311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389,
    397, 401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467,
    479, 487, 491, 499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571,
    577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647, 653,
    659, 661, 673, 677, 683, 691, 701, 709, 719, 727, 733, 739, 743, 751,
    757, 761, 769, 773, 787, 797, 809, 811, 821, 823, 827, 829, 839, 853,
    857, 859, 863, 877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 947,
    953, 967, 971, 977, 983, 991, 997,
)
# product of SMALL; one gcd tells us if any of them divides n, which is
# much cheaper than 168 trial divisions on a large prime
PRIMORIAL = 1
for _p in SMALL:
    PRIMORIAL *= _p


def is_prime(n):
    if n < 2:
        return False
    # deterministic Miller-Rabin; fewer bases are proven enough below
    # the thresholds, the 7-base set covers everything under 2^64
    if n < 4759123141:
        if n < 9080191:
            bases = (31, 73) if n >= 1373653 else (2, 3)
        else:
            bases = (2, 7, 61)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    # Brent's cycle search, gcd batched 128 at a time; the product of
    # differences is only reduced mod n every 4 steps (measured faster
    # than reducing every step, and unrolling cuts loop overhead)
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            i = r
            while i >= 4:
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                i -= 4
            while i:
                y = (y * y + c) % n
                i -= 1
            k = 0
            while k < r and g == 1:
                ys = y
                lim = 128 if r - k > 128 else r - k
                i = 0
                while i + 4 <= lim:
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    y = (y * y + c) % n
                    q *= x - y
                    q %= n
                    i += 4
                while i < lim:
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    i += 1
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1
        q = 1


def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        factor(r, out)
        factor(r, out)
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)


def solve_one(n):
    out = []
    g = gcd(n, PRIMORIAL)
    if g > 1:
        for p in SMALL:
            if g == 1 or p * p > n:
                break
            if g % p == 0:
                g //= p
                while n % p == 0:
                    out.append(p)
                    n //= p
    if n > 1:
        # after stripping primes below 1000, n below 1000^2 must be prime
        if n < 1000000:
            out.append(n)
        else:
            rest = []
            factor(n, rest)
            out.extend(rest)
    out.sort()
    return " ".join(map(str, out))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    cache = {}
    lines = []
    for n in nums[1 : 1 + nums[0]]:
        s = cache.get(n)
        if s is None:
            s = solve_one(n)
            cache[n] = s
        lines.append(s)
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
