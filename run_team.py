"""Batch run: team solution (edge_ids mode + stop-plan mode) vs greedy baseline."""
import csv
import sys
from pathlib import Path


def _load_benchmark():
    here = Path(__file__).resolve().parent
    for c in (here, here / 'benchmarks_v2', Path.cwd(), Path.cwd() / 'benchmarks_v2'):
        if (c / 'benchmark.py').is_file():
            sys.path.insert(0, str(c))
            break

    # 1. Пытаемся сделать так, как задумывал автор команды
    try:
        import benchmarks_v2 as B
        # Проверяем, есть ли там нужные функции
        if hasattr(B, 'read_json') and hasattr(B, 'evaluate'):
            return B
    except ImportError:
        pass

    # 2. Если не вышло (как у тебя), делаем аварийный импорт конкретного файла
    import importlib.util
    benchmark_path = here / 'benchmarks_v2' / 'benchmark.py'
    if not benchmark_path.exists():
        benchmark_path = Path.cwd() / 'benchmarks_v2' / 'benchmark.py'

    spec = importlib.util.spec_from_file_location("benchmark_module", benchmark_path)
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    return B


B = _load_benchmark()
from team_solution import solve_case, strip_edge_ids

cases_dir = Path(sys.argv[1] if len(sys.argv) > 1 else 'benchmarks_v2/cases')
rows = []
paths = sorted(cases_dir.glob('*.json'))
for n, p in enumerate(paths, 1):
    case = B.read_json(p)
    row = {'case': case['id'], 'difficulty': case['difficulty']}
    try:
        sol, _ = solve_case(case)
        r = B.evaluate(case, sol)
        row.update(team_complete=r['complete'], team_make=r['makespan_minutes'],
                   team_km=round(r['distance_km'], 2))
        r2 = B.evaluate(case, strip_edge_ids(sol))
        row.update(auto_make=r2['makespan_minutes'], auto_km=round(r2['distance_km'], 2))
    except Exception as e:
        row.update(team_complete=False, team_make=None, team_km=None,
                   auto_make=None, auto_km=None, error=str(e))
    g = B.evaluate(case, B.greedy(case))
    row.update(greedy_make=g['makespan_minutes'], greedy_km=round(g['distance_km'], 2))
    rows.append(row)
    if n % 100 == 0:
        print(f'{n}/{len(paths)} done', flush=True)

with open('team_vs_greedy.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)

ok = [r for r in rows if r.get('team_complete')]
print(f'complete: {len(ok)}/{len(rows)}')
for diff in ('easy', 'medium', 'hard', 'edge'):
    sub = [r for r in rows if r['difficulty'] == diff]
    sok = [r for r in sub if r.get('team_complete')]
    print(f'  {diff}: {len(sok)}/{len(sub)} complete')
if ok:
    print(f'team   avg makespan {sum(r["team_make"] for r in ok)/len(ok):.2f} min, '
          f'avg km {sum(r["team_km"] for r in ok)/len(ok):.2f}')
    print(f'greedy avg makespan {sum(r["greedy_make"] for r in ok)/len(ok):.2f} min, '
          f'avg km {sum(r["greedy_km"] for r in ok)/len(ok):.2f}')
    wins_km = sum(1 for r in ok if r['team_km'] < r['greedy_km'])
    wins_make = sum(1 for r in ok if r['team_make'] < r['greedy_make'])
    print(f'team better km on {wins_km}/{len(ok)} cases, better makespan on {wins_make}/{len(ok)}')
print('saved team_vs_greedy.csv')