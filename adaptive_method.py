"""
Прямой адаптивный метод решения ИЗЛП:
    c'x -> max,   b_* <= Ax <= b^*,   d_* <= x <= d^*

Реализация построена как revised bounded-variable simplex на расширенной
системе с добавлением "slack" переменных s = Ax:

    A x - s = 0,    d_* <= x <= d^*,    b_* <= s <= b^*

Соответствие с терминологией книги:
    - опорные столбцы J_оп  <->  базисные переменные x
    - опорные строки  I_оп  <->  НЕбазисные (фиксированные на границе) s_i
    - неопорные j (J_н)     <->  небазисные x_j (на границе d_* или d^*)
    - неопорные i (I_н)     <->  базисные s_i (свободные)
    - псевдоплан x-часть æ  <->  базисные x, вычисленные из уравнения
    - оценка beta(x,K_оп)   <->  c'(x_псевдоплан) - c'x  (двойственный разрыв)

Метод двухфазный:
    Фаза 1 - искусственные переменные a_i >= 0, минимизация sum(a_i),
             чтобы получить допустимый опорный план (см. §17 книги).
    Фаза 2 - оптимизация исходной c'x с полученного допустимого плана
             (это и есть §16 - собственно "замена плана" + "замена опоры").
"""

import numpy as np


class InfeasibleError(Exception):
    pass


class UnboundedError(Exception):
    pass


def _primal_simplex_bounded(cext, Aeq, lo, hi, basis, nb_status,
                             max_iter=500, tol=1e-9, verbose=False, log=None):
    """
    Базовый шаг адаптивного метода (bounded-variable primal simplex).
    Предполагается, что стартовая пара (basis, nb_status) ДОПУСТИМА.

    basis     - список из m индексов базисных переменных (== J_оп U I_н в терминах книги)
    nb_status - массив длины N с 'L'/'U' для небазисных переменных
                (== J_н, фиксированные на d_*/d^*,  и I_оп, фиксированные на b_*/b^*)

    Возвращает: basis, nb_status, x (полное решение), history (список (iter, beta))
    """
    N = Aeq.shape[1]
    all_idx = np.arange(N)
    basis = list(basis)
    nb_status = np.array(nb_status, dtype='<U1')
    history = []

    for it in range(max_iter):
        nonbasic = np.array([i for i in all_idx if i not in basis])
        B = Aeq[:, basis]
        Binv = np.linalg.inv(B)

        # --- псевдоплан (текущее базисное решение) ---
        xN = np.where(nb_status[nonbasic] == 'L', lo[nonbasic], hi[nonbasic])
        xB = Binv @ (-(Aeq[:, nonbasic] @ xN))

        # --- вектор потенциалов u и вектор оценок Delta ---
        cB = cext[basis]
        u = Binv.T @ cB
        delta = cext - Aeq.T @ u  # (12.  ) вектор Delta для ВСЕХ переменных

        # --- оценка субоптимальности beta = c'(псевдоплан) - c'x ---
        # т.к. на текущем плане мы УЖЕ стоим в æ (базисное решение), beta для
        # ЭТОГО шага simplex'а есть суммарный потенциал возможного улучшения:
        beta = 0.0
        for j in nonbasic:
            dj = delta[j]
            if nb_status[j] == 'L' and dj > tol:
                beta += dj * (hi[j] - lo[j])
            elif nb_status[j] == 'U' and dj < -tol:
                beta += (-dj) * (hi[j] - lo[j])
        obj = float(cext @ np.zeros(N))
        xfull = np.zeros(N)
        xfull[basis] = xB
        xfull[nonbasic] = xN
        obj = float(cext @ xfull)
        history.append((it, beta, obj))
        if log is not None:
            log.append((it, beta, obj))

        if verbose:
            print(f"  it={it:3d}  beta={beta:.6g}  obj={obj:.6g}")

        # --- критерий оптимальности (14.1)-(14.2) ---
        entering = -1
        enter_dir = 0
        for j in nonbasic:
            dj = delta[j]
            if nb_status[j] == 'L' and dj > tol:
                entering, enter_dir = j, +1
                break
            if nb_status[j] == 'U' and dj < -tol:
                entering, enter_dir = j, -1
                break

        if entering == -1:
            xfull = np.zeros(N)
            xfull[basis] = xB
            xfull[nonbasic] = xN
            return basis, nb_status, xfull, history, True

        # --- направление l_a: изменение базисных переменных при движении entering ---
        w = Binv @ Aeq[:, entering]
        d = -enter_dir * w  # dxB / dt,  t>=0

        # --- шаг theta^0 (16.13): вход ограничен либо своей шириной, либо ---
        # --- тем, что кто-то из базисных первым коснётся своей границы    ---
        tmax = hi[entering] - lo[entering]
        leaving = -1
        leaving_to = None
        for k, bidx in enumerate(basis):
            if d[k] > tol:
                tcap = (hi[bidx] - xB[k]) / d[k]
                if tcap < tmax - 1e-12:
                    tmax, leaving, leaving_to = tcap, bidx, 'U'
            elif d[k] < -tol:
                tcap = (lo[bidx] - xB[k]) / d[k]
                if tcap < tmax - 1e-12:
                    tmax, leaving, leaving_to = tcap, bidx, 'L'

        if tmax == np.inf:
            raise UnboundedError("Задача неограничена вдоль подходящего направления")

        if leaving == -1:
            # "bound flip" - критический индекс j0 упёрся в свою же противоположную
            # границу прежде, чем какой-либо опорный индекс (случай theta^0=theta_x)
            nb_status[entering] = 'U' if enter_dir == +1 else 'L'
        else:
            # замена опоры: entering входит в K_оп, leaving выходит на границу leaving_to
            pos = basis.index(leaving)
            basis[pos] = entering
            nb_status[leaving] = leaving_to

    raise RuntimeError("Превышено число итераций")


def solve_ilp(c, A, d_lo, d_hi, b_lo, b_hi, verbose=False):
    """
    Решает ИЗЛП:  c'x -> max,  b_lo <= Ax <= b_hi,  d_lo <= x <= d_hi
    методом, эквивалентным прямому адаптивному методу (§16-17 книги).
    """
    c = np.asarray(c, float)
    A = np.asarray(A, float)
    d_lo = np.asarray(d_lo, float)
    d_hi = np.asarray(d_hi, float)
    b_lo = np.asarray(b_lo, float)
    b_hi = np.asarray(b_hi, float)

    n = len(c)
    m = A.shape[0]
    N = n + m

    Aeq = np.hstack([A, -np.eye(m)])
    lo = np.concatenate([d_lo, b_lo])
    hi = np.concatenate([d_hi, b_hi])

    full_log = []

    # ---------- ФАЗА 1 (§17): построение начального опорного плана ----------
    # x на границу по знаку c (произвольный, но детерминированный старт),
    # s пока небазисные "как получится", разрыв гасим искусственными a_i.
    x_start = np.where(c >= 0, d_hi, d_lo)
    z = A @ x_start
    s_status = np.where(z >= (b_lo + b_hi) / 2, 'U', 'L')
    s_val = np.where(s_status == 'U', b_hi, b_lo)
    gap = z - s_val  # то, что должно скомпенсировать a_i

    sign = np.where(gap >= 0, 1.0, -1.0)
    a_hi = np.abs(gap) + 1.0  # с запасом
    Aeq1 = np.hstack([Aeq, -np.diag(sign)])
    cext1 = np.concatenate([np.zeros(n), np.zeros(m), -np.ones(m)])  # minimize sum(a) <=> maximize -sum(a)
    lo1 = np.concatenate([lo, np.zeros(m)])
    hi1 = np.concatenate([hi, a_hi])

    basis1 = list(range(n + m, n + m + m))  # a_i базисные
    # массив статусов должен иметь длину N1 = n+m+m; последние m слотов (a_i)
    # изначально базисные, их статус не читается, но слот должен существовать
    nb_status1 = np.array(['L'] * n + list(s_status) + ['L'] * m, dtype='<U1')

    if verbose:
        print("=== ФАЗА 1 (поиск допустимого опорного плана) ===")
    basis1, nb1, xfull1, hist1, opt1 = _primal_simplex_bounded(
        cext1, Aeq1, lo1, hi1, basis1, nb_status1, verbose=verbose, log=full_log)

    infeas = -float(cext1 @ xfull1)  # = sum(a_i) в оптимуме фазы 1
    if infeas > 1e-6:
        raise InfeasibleError(f"Ограничения задачи несовместны (sum a_i = {infeas:.3g})")

    # ---------- ФАЗА 2 (§16): оптимизация исходной целевой функции ----------
    # выкидываем искусственные переменные из рассмотрения (фиксируем их вклад = 0,
    # не даём им снова войти в опору), стартуем с найденной допустимой опоры.
    basis2 = [b for b in basis1 if b < N]
    nb_status2 = nb1[:N].copy()
    # если случайно осталась вырожденная a_i в базисе на нуле - заменим её на
    # первую попавшуюся небазисную переменную с ненулевым столбцом (редкий случай)
    if len(basis2) < m:
        used = set(basis2)
        for bidx in basis1:
            if bidx >= N and bidx not in used:
                # ищем небазисную x/s переменную, чтобы восстановить размер базиса
                for cand in range(N):
                    if cand not in basis2:
                        basis2.append(cand)
                        used.add(cand)
                        break

    if verbose:
        print("\n=== ФАЗА 2 (замена плана / замена опоры до оптимума) ===")
    cext2 = np.concatenate([c, np.zeros(m)])
    basis2, nb2, xfull2, hist2, opt2 = _primal_simplex_bounded(
        cext2, Aeq, lo, hi, basis2, nb_status2, verbose=verbose, log=full_log)

    x_opt = xfull2[:n]
    s_opt = xfull2[n:]
    I_op = [i for i in range(m) if i not in basis2 or False]  # placeholder, см. ниже
    J_op = [j for j in basis2 if j < n]
    I_op = [i for i in range(m) if (n + i) not in basis2]  # s_i небазисна <=> i в I_оп

    return {
        "x": x_opt,
        "obj": float(c @ x_opt),
        "z": A @ x_opt,
        "J_op": sorted(J_op),
        "I_op": sorted(I_op),
        "phase1_iters": len(hist1),
        "phase2_iters": len(hist2),
        "beta_history": [h[1] for h in hist2],
    }


if __name__ == "__main__":
    import numpy as np

    print("Пример 12.1 / 16.1 / 16.2 из книги:")
    print("2x1+x2 -> max, 2<=x1+2x2<=6, -2<=-x1+x2<=-1, 1<=x1<=3, 0<=x2<=2\n")
    res = solve_ilp(c=[2, 1], A=[[1, 2], [-1, 1]],
                     d_lo=[1, 0], d_hi=[3, 2],
                     b_lo=[2, -2], b_hi=[6, -1], verbose=True)
    print(f"\nx* = {res['x']}, obj = {res['obj']}")
    print(f"Опора: I_оп={res['I_op']}, J_оп={res['J_op']}")