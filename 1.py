#Dmytro Stefko KY3
#protokol slepych podpisow cyfrowych bazujacy na DSA

#kody zaimplementowanych funkcji:

def gen_par(b=10):
    #generowanie parametrow p, q, g
    while True:
        p = random_prime(2^b - 1, lbound=2^(b - 1))
        f = factor(p - 1)
        q_cand = [x[0] for x in f if x[0].is_prime()]
        if q_cand:
            q = max(q_cand)
            if (p - 1) % q == 0:
                break

    F = GF(p)
    for g_cand in range(2, p):
        if power_mod(g_cand, q, p) == 1 and power_mod(g_cand, (p - 1)//q, p) != 1:
            g = F(g_cand)
            break

    print("parametry:")
    print(f"p = {p}")
    print(f"q = {q}")
    print(f"g = {g}")
    return p, q, g


def gen_klucz(p, q, g):
    #klucze: x prywatny, y publiczny
    x = randint(1, q - 1)
    y = power_mod(g, x, p)
    print(f"y = g^x mod p = {y}")
    return x, y


def losuj_m(q):
    #wiadomosc m: NWD(m, q) = 1
    while True:
        m = randint(1, q - 1)
        if gcd(m, q) == 1:
            break
    print(f"m = {m}, NWD(m, q) = {gcd(m, q)}")
    return m


def podpis(p, q, g, x, m):
    print("\nKrok 1: B wybiera losowe k")

    while True:
        k = randint(1, q - 1)
        R = power_mod(g, k, p)
        R_int = Integer(R)
        print(f"k = {k}")
        print("\nKrok 2: B oblicza R = g^k mod p")
        print(f"R = {R_int}")
        print(f"NWD(R, q) = {gcd(R_int, q)}")
        if gcd(R_int, q) == 1:
            print("NWD(R, q) = 1, B wysyla R do A")
            break
        else:
            print("NWD(R, q) > 1, powrot do kroku 1")

    print("\nKrok 3: A sprawdza czy NWD(R, q) == 1")
    print("A potwierdza: NWD(R, q) = 1")

    print("\nKrok 4-5: A wybiera a, b i oblicza R1 = R^a * g^b mod p")
    while True:
        a = randint(1, q - 1)
        b = randint(1, q - 1)
        R1 = (power_mod(R_int, a, p) * power_mod(g, b, p)) % p
        R1_int = Integer(R1)
        if gcd(R1_int, q) == 1:
            break
    print(f"a = {a}, b = {b}")
    print(f"R1 = {R1_int}, NWD(R1, q) = {gcd(R1_int, q)}")

    print("\nA oblicza m' = a * m * R * R1^(-1) mod q")
    R1_inv = inverse_mod(R1_int % q, q)
    m_prim = (a * m * R_int * R1_inv) % q
    print(f"m' = {m_prim}")

    print("\nKrok 6: B oblicza s' = R*x + k*m' mod q")
    s_prim = (R_int * x + k * m_prim) % q
    print(f"s' = {s_prim}")

    print("\nKrok 7: A usuwa zaciemnienie")
    R_inv = inverse_mod(R_int % q, q)
    s = (s_prim * R1_int * R_inv + b * m) % q
    r = R1_int % q
    print(f"s = s'*R1*R^(-1) + b*m mod q = {s}")
    print(f"r = R1 mod q = {r}")
    print(f"Podpis: (r, s) = ({r}, {s})")

    return r, s


def wer(p, q, g, y, m, r, s):
    print("\nWeryfikacja:")
    m_inv = inverse_mod(m, q)
    gs = power_mod(g, s, p)
    y_inv = power_mod(y, -r % q, p)
    #T = (g^s * y^(-r))^(m^(-1)) mod p
    T = power_mod((gs * y_inv) % p, m_inv, p)
    T_int = Integer(T)
    print(f"T = {T}")
    print(f"T mod q = {T_int % q}, r = {r}")

    if T_int % q == r:
        print("Nice, nice, podpis jest poprawny")
    else:
        print(":(((, podpis nie jest poprawny")


#sekwencje wywolan funkcji realizujacych kroki protokolu:
def demo():
    p, q, g = gen_par()
    x, y = gen_klucz(p, q, g)
    m = losuj_m(q)
    r, s = podpis(p, q, g, x, m)
    wer(p, q, g, y, m, r, s)

demo()

#_______________________________________________________________
#Output b=100:
#parametry:
#p = 679874305244352607118530945757
#q = 182958639732064748955471191
#g = 8334
#y = g^x mod p = 507952874961561199930948204774
#m = 72409577974542669914297021, NWD(m, q) = 1

#Krok 1: B wybiera losowe k
#k = 106830686311813727197545331

#Krok 2: B oblicza R = g^k mod p
#R = 31234527341842305608696951415
#NWD(R, q) = 1
#NWD(R, q) = 1, B wysyla R do A

#Krok 3: A sprawdza czy NWD(R, q) == 1
#A potwierdza: NWD(R, q) = 1

#Krok 4-5: A wybiera a, b i oblicza R1 = R^a * g^b mod p
#a = 142389321189384983156452031, b = 114524309273400983117863883
#R1 = 627100472642914927020040056664, NWD(R1, q) = 1

#A oblicza m' = a * m * R * R1^(-1) mod q
#m' = 147423434856602879982062124

#Krok 6: B oblicza s' = R*x + k*m' mod q
#s' = 27846709430539791974814488

#Krok 7: A usuwa zaciemnienie
#s = s'*R1*R^(-1) + b*m mod q = 2791167449214595696123473
#r = R1 mod q = 101214281129032349640285107
#Podpis: (r, s) = (101214281129032349640285107, 2791167449214595696123473)

#Weryfikacja:
#T = 627100472642914927020040056664
#T mod q = 101214281129032349640285107, r = 101214281129032349640285107
#Nice, nice, podpis jest poprawny"