import random
import math


def generate_vrptw_instance(n, Q, seed=None, area=100, speed=1.0,
                             demand_range=(1, 10), service_range=(5, 15),
                             window_width_range=(20, 50), horizon_slack=1.5):
    """
    Генерирует один экземпляр VRP-TW: n клиентов + депо (узел 0).

    Ключевая идея по согласованности временных окон (обсуждали раньше):
    окна НЕЛЬЗЯ генерировать полностью случайно и независимо от расстояний -
    иначе легко получить окно, которое физически недостижимо (закрывается
    раньше, чем машина успеет доехать от депо). Поэтому здесь окно строится
    ВОКРУГ времени прямой поездки от депо: e_i = t_{0i} + случайный сдвиг,
    l_i = e_i + случайная ширина окна.
    """
    if seed is not None:
        random.seed(seed)

    V = range(0, n + 1)  # 0 - депо
    coords = {i: (random.uniform(0, area), random.uniform(0, area)) for i in V}

    # ===== расстояния и время в пути (пропорционально расстоянию) =====
    dist_dict = {}
    time_dict = {}
    for i in V:
        for j in V:
            if i != j:
                dx = coords[i][0] - coords[j][0]
                dy = coords[i][1] - coords[j][1]
                d = math.hypot(dx, dy)
                dist_dict[(i, j)] = round(d, 2)
                time_dict[(i, j)] = round(d / speed, 2)  # время = расстояние / скорость

    # ===== спрос и время обслуживания только для клиентов (не для депо) =====
    D = {i: random.randint(*demand_range) for i in range(1, n + 1)}
    S = {i: random.randint(*service_range) for i in range(1, n + 1)}

    # проверка: ни один отдельный клиент не должен превышать вместимость машины
    for i, d in D.items():
        if d > Q:
            raise ValueError(f"Спрос клиента {i} ({d}) больше вместимости Q={Q} - "
                              f"такого клиента в принципе нельзя обслужить одной машиной")

    # ===== согласованные временные окна =====
    # ИСПРАВЛЕНО: раньше окно каждого клиента строилось независимо, только
    # от расстояния до депо (e_i = t_0i + сдвиг). Это НЕ учитывало время в
    # пути МЕЖДУ клиентами - в результате окна двух клиентов могли быть оба
    # "рядом с депо по времени", но сами клиенты далеко друг от друга, и
    # ни один порядок объезда не проходил по окнам (проверено полным
    # перебором - модель получала infeasible не из-за ошибки в Pyomo-коде,
    # а из-за несогласованных входных данных).
    #
    # Новый подход: сначала симулируем ОДИН случайный порядок объезда всех
    # клиентов подряд (как будто это один большой гарантированно
    # допустимый маршрут), считаем реальное время прибытия к каждому по
    # этой цепочке, и уже вокруг этого времени ставим окно с небольшим
    # люфтом. Так гарантированно существует хотя бы одно решение (этот же
    # порядок), а солвер уже сам ищет лучшее/делит на К маршрутов.
    order = list(range(1, n + 1))
    random.shuffle(order)

    arrival = {}
    b = 0.0
    prev = 0
    for c in order:
        travel = time_dict[(prev, c)]
        b = b + (S[prev] if prev != 0 else 0.0) + travel
        arrival[c] = b
        prev = c

    E, L = {}, {}
    for i in range(1, n + 1):
        half_width = random.uniform(*window_width_range) / 2
        E[i] = round(max(0.0, arrival[i] - half_width), 2)
        L[i] = round(arrival[i] + half_width, 2)

    # горизонт планирования - депо должно успеть принять всех обратно
    horizon = max(L[i] + S[i] + time_dict[(i, 0)] for i in range(1, n + 1))
    horizon = round(horizon * horizon_slack, 2)

    return {
        "coords": coords,
        "dist_dict": dist_dict,
        "time_dict": time_dict,
        "D": D,
        "S": S,
        "E": E,
        "L": L,
        "horizon": horizon,
    }


def min_vehicles_needed(D, Q):
    """Нижняя оценка на число машин K (без учёта времени, только по вместимости)."""
    return math.ceil(sum(D.values()) / Q)


if __name__ == "__main__":
    n = 5
    Q = 20
    data = generate_vrptw_instance(n=n, Q=Q, seed=42)

    dist_dict = data["dist_dict"]
    time_dict = data["time_dict"]
    D = data["D"]
    S = data["S"]
    E = data["E"]
    L = data["L"]

    K = min_vehicles_needed(D, Q)

    print(f"n={n}, Q={Q}, минимально необходимое K={K}, горизонт={data['horizon']}")
    print("Спрос:", D)
    print("Окна (e, l):", {i: (E[i], L[i]) for i in D})