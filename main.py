
from vectors import Vector

if __name__ == "__main__":

    a = Vector(3, 4)
    # b = Vector(1, 2)

    print("a =", a)
    # print("b =", b)
    print("a normalized =", a.normalize())
    # print("b normalized =", b.normalize())

    b=a/2
    print("b =", b)
    print("b normalized =", b.normalize())

    print(a == b)
    print(a.normalize() == b.normalize()      )

    print(a[0], b[1])

