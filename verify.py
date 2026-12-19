"""Independent small checks of the R5 derivation. Python 3, standard library only."""
from math import pi, sin, cos, sqrt, acos, isclose

omega, eps, beta = pi / 0.8, 0.12, 0.8
f = (0.220829, -0.161658, -0.059171)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def pulse(k, n=4096):
    """Simpson integration of sin(nu*(tau-t)) and cos(nu*(tau-t)) kernels."""
    nu = sqrt(omega**2+k)
    tau = pi/nu
    z = p = 0.0
    for i in range(n+1):
        u = i/n
        weight = 1 if i in (0,n) else (2 if i%2==0 else 4)
        dg = 4*pi*sin(pi*u)**3*cos(pi*u)
        angle = nu*tau*(1-u)
        z += weight*sin(angle)*dg/nu
        p += weight*cos(angle)*dg
    return z/(3*n), p/(3*n)


def four(k):
    q, p = pulse(k)
    assert abs(q)<1e-12 and abs(p+16/15)<1e-12
    # Half-period homogeneous transition equals minus identity.
    z = v = 0.0
    for sign in (1,-1,1,-1):
        z, v = -z+sign*q, -v+sign*p
    assert abs(z)<1e-12 and abs(v-64/15)<1e-12
    return tuple(omega**2*eps*a*v for a in f)


def observe(dq):
    """Linear release map, evaluated on a centered scalene example."""
    x = ((-.8,-.3),(.7,-.5),(.1,.8))
    scale = sqrt(2.25/sum(dot(v,v) for v in x))
    x = tuple(tuple(a*scale for a in v) for v in x)
    edges = []
    for i,j in ((0,1),(1,2),(2,0)):
        dx = [x[i][r]-x[j][r] for r in (0,1)]
        h = [x[i][r]*dq[i]-x[j][r]*dq[j] for r in (0,1)]
        edges.append((dot(dx,dx),-2*beta*dot(dx,h)))
    assert len({pair[0] for pair in edges})==3
    return [y for _,y in sorted(edges)]


def estimate(y,dt):
    den = 2*sum(dot(a,a) for a in y[1:-1])
    if den<1e-18:
        return None
    c = sum(dot(y[j], [u+v for u,v in zip(y[j-1],y[j+1])])
            for j in range(1,len(y)-1))/den
    if abs(c)>1:
        return None
    return acos(c)/dt


def wait(freq, mode, dt=.18):
    # Pure mode, zero initial displacement, opposite initial rates.
    y=[observe([2*p*sin(freq*j*dt)/freq for p in mode]) for j in range(9)]
    return estimate(y,dt)


if __name__=='__main__':
    assert abs(sum(f))<1e-15
    assert wait(omega,(0,0,0)) is None
    print("Common input: no transverse signal; K unavailable.")
    for k in (0,1.7,3.6,5,7.2,10,14):
        nu=sqrt(omega**2+k)
        p=four(k)
        jerk=observe([2*v for v in p])
        assert max(map(abs,jerk))>1e-5
        w0=wait(omega,(1,1,1))
        w1=wait(nu,p)
        est=w1**2-w0**2
        assert isclose(k,est,abs_tol=1e-10)
        print("K = %4.1f | wait fit = %10.6f | max |delta Q'''| = %.6f" %
              (k,abs(est) if abs(est)<1e-10 else est,max(map(abs,jerk))))
    wrong=(pi/(1.5*pi/sqrt(omega**2+3.6)))**2-omega**2
    assert abs(wrong+6.96736493)<1e-6
    print("K = 3.6 | wrong half-period assumption = %.6f" % wrong)
