"""Numerical allowances for the cut count. All equalities are in integers or fractions."""
from fractions import Fraction as F


def main():
    # A coefficient pair bounds the multiple of D^2 and the constant separately.
    # Normalize by D^2 and use D>=2 and the stronger sum-of-mass bound one.
    orientation = 4 * (F(5, 2)*12 + 12 + F(6, 4))
    assert orientation < 1000

    cubic_bad = 40 + 1 + 2 + 15
    assert cubic_bad <= 100
    cubic_abs = 4 + 5 + (4 + 4 + 2 + 6 + 6)*20
    assert cubic_abs < 500 and 9 + (1 + 500)*100 < 10**6
    assert (24 + F(2, 4))*10**6 < 10**8

    quartic_bad = 3 + 12 + 3 + 1 + 6 + 1
    assert quartic_bad < 100
    trans = 22 + 81 + 10 + 10 + 2 + 100
    facilities = 44 + 280 + 192
    indicators = 45 + 327
    routes = 120 + 40 + 20 + 20 + 120 + 20 + 92
    assert 8 + trans*7 + facilities*8 + indicators*3 + routes*14 < 10**5
    assert trans*2 + facilities + indicators*4*10 < 10**5
    assert facilities < 2*10**5
    assert 10**5 + 100*10**5 < 8*10**8
    assert 6*(2+2+2+4) + F(4, 4) + 24 < 100

    # One-exit 1/4 <= (3/2)H+2mu(c)+Delta+2B with at most ten other marks.
    H, R, tail_gap, en = 6*(2+4), 6*20, 6*2, 2*12
    ac, cc = F(10, 4), F(3, 4)
    delta = tail_gap + 7*H + 8*cc + F(en, 2)
    exceptions = ac + F(7, 4)*R + F(3*10, 4)*H + F(10*en, 4)
    assert 4*(F(3, 2)*H + 2*cc + delta + 2*exceptions) < 10**5

    # Use E+t as one unit throughout the clipping computation.
    Hb, b0 = 28, 2
    assert 2 + 1 + 2*(Hb+2*b0) + 1000 + 10**8 < 10**12
    assert 6 + 2 + 2*(Hb+2*b0) + 2*10**10 < 10**12
    assert 1 + 512*(2+2*Hb + (2+F(1, 8)+2)*10**12) < 10**16
    assert 5*10**16 <= 10**18
    # (2D-1)^2+2 <=4D^2, and 4K+24D^2+D^2 <=129D^2.
    assert 4 + 4*26 + 24 + 1 <= 140 and 4*3 <= 15
    assert 9 + F(1, 2) + F(75, 9) < 20
    A = 31280 + 45*10**18*140
    B = 45*10**18*35
    assert 2*A + B*B <= 10**48
    assert (10**48*(78*3**22)**6).bit_length() == 407
    # Each alteration here fails the named bound in a tight endpoint case.
    assert 1 + 512*(2+2*Hb+(2+F(1, 8)+2)*10**12) > 10**15
    assert 2*A + B*B > 10**42
    assert (10**48*(78*3**22)**6) >= 2**406
    print("PASS local score, exception, mass and mark multiplicity allowances")
    print("PASS one-exit, cubic-leaf and quartic supplier counts")
    print("PASS shallow count 10^18, order coefficient 10^48, cutoff exponent 407")
    print("PASS reduced discharging, square-absorption and cutoff constants rejected")


if __name__ == "__main__":
    main()
