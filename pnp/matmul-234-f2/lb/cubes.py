import sys
def cubes(r, nmax):
    out = []
    for n1 in range(nmax, -1, -1):
        for n2 in range(min(n1, nmax), -1, -1):
            for n3 in range(min(n2, nmax), -1, -1):
                k = r - n1 - n2 - n3
                if k >= 0: out.append((n1, n2, n3, k))
    return out
if __name__ == '__main__':
    r, nmax = int(sys.argv[1]), int(sys.argv[2])
    for c in cubes(r, nmax): print(','.join(map(str, c)))
