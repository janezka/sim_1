
from vectors import Vector
from box2d import Body,Box2d,G


if __name__ == "__main__":
    default_g = G*1e2
    # default_m = 1/default_g
    default_m = 10
    default_d = 1


    p1 = Vector(3*default_d, 4*default_d)
    v1 = Vector(0, 0)

    b1=Body(p1, default_m, v1)


    p2 = Vector(-3*default_d, -4*default_d)
    v2 = Vector(0, 0)

    b2=Body(p2, default_m, v2)

    s = Box2d([b1,b2], G=default_g, record=True)

    print( s , b1, b2 )

    for _ in range(int(5e3)):
        s.step()

    print( s, s.total_momentum() , b1, b2 )

    for path in s.save_trajectories():
        print("saved", path)


