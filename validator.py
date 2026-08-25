from collections import Counter

def route_cost(route, dist):
    if not route:
        return 0
    total = dist[0, route[0]]
    for a, b in zip(route, route[1:]):
        total += dist[a, b]
    total += dist[route[-1], 0]
    return total


def used_routes(solution):
    return sum(1 for route in solution.values() if len(route) > 0)


def normalize_solution(solution):
    """Удалить пустые маршруты и перенумеровать."""
    routes = [route for route in solution.values() if len(route) > 0]
    return {i + 1: route[:] for i, route in enumerate(routes)}


def validate_solution(problem, solution, dist=None, expected_K=None, require_exact_K=False):
    n = problem['dimension']
    demand = problem['demand']
    Q = problem['capacity']

    customers = set(range(1, n))
    all_seen = []
    errors = []

    # Проверка маршрутов
    for rid, route in solution.items():
        # 0 не должен лежать внутри route
        if any(v == 0 for v in route):
            errors.append(f"Route {rid}: depot 0 found inside route")

        # корректность индексов
        bad_ids = [v for v in route if v < 1 or v >= n]
        if bad_ids:
            errors.append(f"Route {rid}: invalid customer ids {bad_ids}")

        load = sum(demand[v] for v in route)
        if load > Q:
            errors.append(f"Route {rid}: overload {load} > {Q}")

        all_seen.extend(route)

    # Проверка уникальности/полноты покрытия
    cnt = Counter(all_seen)
    duplicates = [v for v, c in cnt.items() if c > 1]
    if duplicates:
        errors.append(f"Duplicated customers: {duplicates}")

    seen_set = set(all_seen)
    missing = sorted(customers - seen_set)
    if missing:
        errors.append(f"Missing customers: {missing}")

    extra = sorted(seen_set - customers)
    if extra:
        errors.append(f"Extra invalid customers: {extra}")

    # Число реально использованных маршрутов
    num_used = used_routes(solution)

    if expected_K is None and 'K' in problem:
        expected_K = problem['K']

    if expected_K is not None:
        if require_exact_K:
            if num_used != expected_K:
                errors.append(f"Used {num_used} routes, expected exactly {expected_K}")
        else:
            if num_used > expected_K:
                errors.append(f"Used {num_used} routes, expected at most {expected_K}")

    total_cost = None
    if dist is not None:
        total_cost = sum(route_cost(route, dist) for route in solution.values())

    return {
        'ok': len(errors) == 0,
        'errors': errors,
        'num_routes': num_used,
        'total_cost': total_cost
    }