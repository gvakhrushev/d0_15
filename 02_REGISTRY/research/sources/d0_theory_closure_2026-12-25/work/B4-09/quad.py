"""К SYMMETRIC_RU.md. rows.site_rows, где счёт берётся только по одной четверти петель (s, u); None значит все четыре, 0 значит s = u. Текст функции берётся из rows.py, меняется только список петель."""
import inspect, rows
src = inspect.getsource(rows.site_rows); old = 'for s in (1, -1) for u in (1, -1)]'; assert src.count(old) == 1
ns = dict(vars(rows)); exec(src.replace('scales=(0,)):', 'scales=(0,), q=None):').replace(old, 'for s in (1, -1) for u in (1, -1) if q is None or (s, u) == q or (q == 0 and s == u)]'), ns)
quad_rows = ns['site_rows']; QUADS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
