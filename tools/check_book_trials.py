"""Book 03. Replay both sides of each integer threshold without binary floats."""
from decimal import Decimal as D, localcontext
from math import comb
from pathlib import Path


def replay(precision):
    with localcontext() as ctx:
        ctx.prec = precision
        p = (D(5).sqrt() - 1) / 2
        for j, n in [(4, 8097), (16, 835352687)]:
            a = p ** (2*j + 2)
            g = a*(1-a)*(1-p.sqrt())**2 / (1-a+a*p)
            assert (1-g)**n <= D('.05') < (1-g)**(n-1)
        x = (p/(1-a*(1-p))-p)**2 / (p*(1-p))

        def lower(m):
            return (1-g)**m * (D('.95') - (D('.0475')*((1+x)**m-1)).sqrt())

        def stopped(q):
            return sum(comb(256, k)*q**k*(1-q)**(256-k) for k in range(173))

        m = 820979828
        assert lower(m) > D('.05') > lower(m+1)
        assert stopped(p) > D('.96') and stopped(1/(1+p*p)) < D('.03915')
        assert D(n+256)/(m+1) < D('1.02')
        book = next((Path(__file__).resolve().parents[1]/'01_BOOKS').glob('BOOK_03*')).read_text()
        for count in (8097, n, n+256, m):
            assert f'{count:,}'.replace(',', '{,}') in book
        for value in (lower(m), lower(m+1)):
            assert f'{value:.14f}' in book
        print(precision, g, lower(m), lower(m+1))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for digits in (50, 90):
        replay(digits)
