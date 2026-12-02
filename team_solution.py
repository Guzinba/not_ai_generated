"""Team prototype v2: portfolio of two heuristics + closure-aware time-dependent routing."""
import heapq
import json
import sys
from pathlib import Path

INF = float('inf')


class Graph:
    def __init__(self, case):
        self.period = case['period']
        self.edges = {e['id']: e for e in case['edges']}
        self.out = {}
        for e in case['edges']:
            self.out.setdefault(e['from'], []).append(e)

    def travel(self, edge):
        return edge['travel_minutes'][self.period]

    def dijkstra(self, src, t0=0.0, closures=()):
        best = {src: t0}
        km = {src: 0.0}
        parent = {}
        pq = [(t0, src)]
        while pq:
            t, u = heapq.heappop(pq)
            if t > best.get(u, INF):
                continue
            for e in self.out.get(u, ()):
                eid = e['id']
                closed = False
                for m, s in closures:
                    if m > t:
                        break
                    if eid in s:
                        closed = True
                        break
                if closed:
                    continue
                v = e['to']
                nt = t + self.travel(e)
                if nt < best.get(v, INF):
                    best[v] = nt
                    km[v] = km[u] + e['distance_km']
                    parent[v] = (u, eid)
                    heapq.heappush(pq, (nt, v))
        return best, km, parent

    def path_ids(self, parent, src, dst):
        ids = []
        u = dst
        while u != src:
            pu, eid = parent[u]
            ids.append(eid)
            u = pu
        ids.reverse()
        return ids


def solve_static(case, graph, cache, closures, deadline):
    """Nearest-donor pairing + LPT assignment. Good km, weak makespan."""
    stations = case['stations']
    node_of = {s['id']: s['node_id'] for s in stations}
    delta = {s['id']: s['available'] - s['target'] for s in stations}
    sup = {k: v for k, v in delta.items() if v > 0}
    dem = {k: -v for k, v in delta.items() if v < 0}

    def smin(a, b):
        return 0.0 if a == b else cache[a][0].get(b, INF)

    tasks = []
    for d in sorted(dem, key=lambda s: -dem[s]):
        while dem[d] > 0:
            cands = [s for s in sup if sup[s] > 0]
            if not cands:
                return None
            src = min(cands, key=lambda s: (smin(node_of[s], node_of[d]), s))
            amt = min(dem[d], sup[src], 10)
            tasks.append((src, d, amt))
            dem[d] -= amt
            sup[src] -= amt

    vans = {t['id']: {'node': t['start_node_id'], 'time': 0.0, 'km': 0.0, 'stops': []}
            for t in case['trucks']}
    for src, dst, amt in sorted(tasks, key=lambda t: -t[2]):
        def est(vid):
            v = vans[vid]
            return v['time'] + smin(v['node'], node_of[src]) + smin(node_of[src], node_of[dst])
        vans[min(vans, key=est)]['stops'].append((src, dst, amt))

    routes = []
    for tid, v in vans.items():
        if not v['stops']:
            continue
        node, time, km = v['node'], 0.0, 0.0
        stops = []
        for src, dst, amt in v['stops']:
            for target, kind in ((src, 'pickup'), (dst, 'drop')):
                tn = node_of[target]
                if tn == node:
                    ids = []
                else:
                    b, k, p = graph.dijkstra(node, time, closures)
                    if tn not in b:
                        return None
                    ids = graph.path_ids(p, node, tn)
                    time = b[tn]
                    km += k[tn]
                stop = {'station_id': target, 'edge_ids': ids}
                stop[kind] = amt
                stops.append(stop)
                node = tn
        if time > deadline + 1e-9:
            return None
        v['time'], v['km'] = time, km
        routes.append({'truck_id': tid, 'stops': stops})
    makespan = max((v['time'] for v in vans.values()), default=0.0)
    km = sum(v['km'] for v in vans.values())
    report = [(t, round(v['time'], 2), round(v['km'], 2)) for t, v in vans.items()]
    return {'routes': routes, 'makespan': makespan, 'km': km, 'report': report}


def solve_dynamic(case, graph, cache, closures, deadline):
    """Greedy-style online (donor, van) choice per chunk, closure-aware paths."""
    stations = {s['id']: s for s in case['stations']}
    node_of = {sid: s['node_id'] for sid, s in stations.items()}
    balance = {sid: s['available'] - s['target'] for sid, s in stations.items()}
    vans = {t['id']: {'node': t['start_node_id'], 'time': 0.0, 'km': 0.0, 'stops': []}
            for t in case['trucks']}

    def smin(a, b):
        return 0.0 if a == b else cache[a][0].get(b, INF)

    def skm(a, b):
        return 0.0 if a == b else cache[a][1].get(b, INF)

    for dest in sorted(balance, key=lambda s: (balance[s], s)):
        while balance[dest] < 0:
            dn = node_of[dest]
            est = []
            for src, supply in balance.items():
                if supply <= 0:
                    continue
                sn = node_of[src]
                leg = smin(sn, dn)
                if leg == INF:
                    continue
                count = min(supply, -balance[dest], 10)
                for tid, v in vans.items():
                    f = v['time'] + smin(v['node'], sn) + leg
                    if f == INF:
                        continue
                    est.append((f, (skm(v['node'], sn) + skm(sn, dn)) / count, tid, src))
            est.sort(key=lambda x: (x[0], x[1]))
            chosen = None
            for _, _, tid, src in est[:8]:
                v = vans[tid]
                sn = node_of[src]
                b1, k1, p1 = graph.dijkstra(v['node'], v['time'], closures)
                if sn not in b1:
                    continue
                b2, k2, p2 = graph.dijkstra(sn, b1[sn], closures)
                if dn not in b2:
                    continue
                count = min(balance[src], -balance[dest], 10)
                finish = b2[dn]
                km = k1[sn] + k2[dn]
                key = (finish, km / count, tid, src)
                if chosen is None or key < chosen[0]:
                    chosen = (key, tid, src, count,
                              graph.path_ids(p1, v['node'], sn),
                              graph.path_ids(p2, sn, dn), finish, km)
            if chosen is None:
                return None
            _, tid, src, count, ids1, ids2, finish, km = chosen
            v = vans[tid]
            v['stops'].append({'station_id': src, 'pickup': count, 'edge_ids': ids1})
            v['stops'].append({'station_id': dest, 'drop': count, 'edge_ids': ids2})
            v['node'], v['time'], v['km'] = dn, finish, v['km'] + km
            balance[src] -= count
            balance[dest] += count

    routes = [{'truck_id': t, 'stops': v['stops']} for t, v in vans.items() if v['stops']]
    makespan = max((v['time'] for v in vans.values()), default=0.0)
    km = sum(v['km'] for v in vans.values())
    report = [(t, round(v['time'], 2), round(v['km'], 2)) for t, v in vans.items()]
    return {'routes': routes, 'makespan': makespan, 'km': km, 'report': report}


def local_search_makespan(case, graph, closures, deadline, initial_solution, max_iters=30):
    # Создаем словарь для быстрого доступа к узлам
    stations = {s['id']: s for s in case['stations']}
    node_of = {sid: s['node_id'] for sid, s in stations.items()}

    def simulate(routes):
        vans = {r['truck_id']: {'node': next(t['start_node_id'] for t in case['trucks'] if t['id'] == r['truck_id']),
                                'time': 0.0, 'km': 0.0, 'stops': list(r['stops'])} for r in routes}

        for tid, v in vans.items():
            node = v['node']
            time = 0.0
            km = 0.0
            for stop in v['stops']:
                tn = node_of[stop['station_id']]  # Теперь node_of доступен
                if tn != node:
                    b, k, p = graph.dijkstra(node, time, closures)
                    if tn not in b:
                        return None  # Недостижимо
                    time = b[tn]
                    km += k[tn]
                    node = tn
            v['time'] = time
            v['km'] = km
        return vans

    best_routes = [dict(r, stops=list(r['stops'])) for r in initial_solution['routes']]
    vans = simulate(best_routes)
    if not vans:
        return initial_solution

    best_makespan = max(v['time'] for v in vans.values())
    best_km = sum(v['km'] for v in vans.values())

    for _ in range(max_iters):
        slowest_tid = max(vans, key=lambda t: vans[t]['time'])
        slowest_v = vans[slowest_tid]

        if len(slowest_v['stops']) <= 2:
            break

        improved = False

        for target_tid in vans:
            if target_tid == slowest_tid:
                continue

            if len(slowest_v['stops']) < 2:
                continue

            moved_stops = slowest_v['stops'][-2:]
            new_slow_stops = slowest_v['stops'][:-2]

            target_v = vans[target_tid]
            new_target_stops = target_v['stops'] + moved_stops

            # --- ИДЕЯ 1: Умный выбор соседа (проверка расстояния) ---
            target_node = target_v['node']
            pickup_station = moved_stops[0]['station_id']
            pickup_node = node_of[pickup_station]

            if pickup_node != target_node:
                b, k, _ = graph.dijkstra(target_node, target_v['time'], closures)
                if pickup_node not in b:
                    continue
                # Если ехать больше 15 минут, пропускаем
                if b[pickup_node] - target_v['time'] > 15.0:
                    continue
            # -----------------------------------------------------------

            test_routes = []
            for r in best_routes:
                if r['truck_id'] == slowest_tid:
                    test_routes.append({'truck_id': slowest_tid, 'stops': new_slow_stops})
                elif r['truck_id'] == target_tid:
                    test_routes.append({'truck_id': target_tid, 'stops': new_target_stops})
                else:
                    test_routes.append(r)

            test_vans = simulate(test_routes)
            if not test_vans:
                continue

            new_makespan = max(v['time'] for v in test_vans.values())
            new_km = sum(v['km'] for v in test_vans.values())

            if new_makespan < best_makespan - 1e-9 and new_km <= best_km + 5.0:
                best_routes = test_routes
                vans = test_vans
                best_makespan = new_makespan
                best_km = new_km
                improved = True
                break

        if not improved:
            break

    return {'routes': best_routes}


def solve_case(case):
    graph = Graph(case)
    deadline = case['deadline_minutes']
    closures = sorted(((ev['at_minute'], frozenset(ev['edge_ids']))
                       for ev in case.get('events', [])), key=lambda x: x[0])
    points = sorted({s['node_id'] for s in case['stations']} |
                    {t['start_node_id'] for t in case['trucks']})
    cache = {}
    for p in points:
        b, k, _ = graph.dijkstra(p)
        cache[p] = (b, k)

    cands = []
    for fn in (solve_static, solve_dynamic):
        try:
            res = fn(case, graph, cache, closures, deadline)
        except Exception:
            res = None
        if res:
            cands.append(res)

    feasible = [c for c in cands if c['makespan'] <= deadline + 1e-9]
    pool = feasible or cands
    if not pool:
        return {'routes': []}, []

    # Выбираем лучшее по км
    # Оригинальный выбор (по км)
    best_by_km = min(pool, key=lambda c: (c['km'], c['makespan']))

    # Наш новый выбор (по балансу км и makespan)
    # Находим минимальный makespan и минимальный km среди всех кандидатов
    min_make = min(c['makespan'] for c in pool)
    min_km = min(c['km'] for c in pool)

    # Нормализуем (чтобы значения были от 0 до 1) и складываем
    def balance_score(c):
        # Чтобы избежать деления на ноль, берем max(..., 1e-5)
        k_ratio = c['km'] / max(min_km, 1e-5)
        m_ratio = c['makespan'] / max(min_make, 1e-5)
        return 0.7 * k_ratio + 0.3 * m_ratio  # 70% км, 30% время

    best_balanced = min(pool, key=balance_score)

    # Выбираем лучшее: если сбалансированное решение ненамного хуже по км (до 10%),
    # но выигрывает по времени, берем его.
    if best_balanced['km'] <= best_by_km['km'] * 1.10 and best_balanced['makespan'] < best_by_km['makespan']:
        best = best_balanced
    else:
        best = best_by_km

    # ДОБАВЛЯЕМ ЛОКАЛЬНЫЙ ПОИСК
    improved = local_search_makespan(case, graph, closures, deadline,
                                     {'routes': best['routes']})

    # Импортируем оценщик напрямую здесь, чтобы PyCharm не ругался
    try:
        import sys
        from pathlib import Path
        here = Path(__file__).resolve().parent
        for c in (here, here / 'benchmarks_v2', Path.cwd(), Path.cwd() / 'benchmarks_v2'):
            if (c / 'benchmark.py').is_file():
                sys.path.insert(0, str(c))
                break

        import benchmark as B

        # Проверяем, что локальный поиск не сломал решение
        res = B.evaluate(case, improved)
        if res['complete']:
            return improved, best['report']
    except Exception as e:
        # Если что-то пошло не так (например, ошибка импорта), просто игнорируем
        pass

    # Возвращаем оригинал, если улучшение не удалось
    return {'routes': best['routes']}, best['report']


def strip_edge_ids(sol):
    return {'routes': [{'truck_id': r['truck_id'],
                        'stops': [{k: v for k, v in s.items() if k != 'edge_ids'}
                                  for s in r['stops']]} for r in sol['routes']]}


def main():
    case_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    case = json.loads(case_path.read_text(encoding='utf-8'))
    sol, report = solve_case(case)
    out_path.write_text(json.dumps(sol, ensure_ascii=False, indent=2), encoding='utf-8')
    auto = out_path.with_name(out_path.stem + '_auto.json')
    auto.write_text(json.dumps(strip_edge_ids(sol), ensure_ascii=False, indent=2), encoding='utf-8')
    for tid, finish, km in report:
        print(f'{tid}: finish={finish} min, km={km}')
    print('saved', out_path, 'and', auto)
    if '--eval' in sys.argv:
        here = Path(__file__).resolve().parent
        for c in (here, here / 'benchmarks_v2', Path.cwd(), Path.cwd() / 'benchmarks_v2'):
            if (c / 'benchmark.py').is_file():
                sys.path.insert(0, str(c))
                break
        import benchmark as B
        res = B.evaluate(case, sol)
        print('complete:', res['complete'], '| makespan:', res['makespan_minutes'],
              '| distance_km:', round(res['distance_km'], 2),
              '| unmet:', res['unmet_target'], '| reroutes:', res['reroute_count'])


if __name__ == '__main__':
    main()