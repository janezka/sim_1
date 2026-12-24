
import math

from sim import Body, Box2d, G, Vector


if __name__ == "__main__":
    default_g = G*1e4
    # default_m = 1/default_g
    default_m = 10
    default_d = 1
    tangent_factor = 0.9                                          # fraction of circular speed

    steps = int(9.9e4)

    p1 = Vector(3*default_d, 4*default_d)
    p2 = Vector(-3*default_d, -4*default_d)

    # Small initial tangent velocity: perpendicular to the line joining the
    # bodies, opposite for each body, so total momentum stays zero.
    r = p1 - p2
    tangent = Vector(-r.y, r.x).normalize()
    v_circular = math.sqrt(default_g * default_m / (2 * abs(r)))  # circular orbit, 2 equal masses
    v1 = tangent * (tangent_factor * v_circular)
    v2 = -v1

    b1=Body(p1, default_m, v1)

    b2=Body(p2, default_m, v2)

    s = Box2d([b1,b2], G=default_g, record=True)

    print( s , b1, b2 )

    for _ in range(steps):
        s.step()

    print( s, s.total_momentum() , b1, b2 )

    for path in s.save_trajectories():
        print("saved", path)


