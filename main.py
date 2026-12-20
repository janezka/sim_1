
from vectors import Vector
from box2d import Body,Box2d


if __name__ == "__main__":

    p1 = Vector(3e6, 4e6)
    v1 = Vector(0, 0)

    b1=Body(p1,1e13,v1)


    p2 = Vector(-4e6, -3e6)
    v2 = Vector(0, 0)

    b2=Body(p2,1e13,v2)

    s = Box2d([b1,b2])

    print( s , b1, b2 )

    s.step(1e3)

    print( s, s.total_momentum() , b1, b2 )


