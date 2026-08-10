from pyomo.environ import *
from vrptw_generator import generate_vrptw_instance, min_vehicles_needed

# ===== 1. Данные из генератора =====
n = 20
Q = 20
data = generate_vrptw_instance(n=n, Q=Q, seed=42)

dist_dict = data["dist_dict"]
time_dict = data["time_dict"]
D = data["D"]
S = data["S"]
E = data["E"]
L = data["L"]

# K берём как минимально необходимое по вместимости (см. примечание в generate_vrptw_instance) -
# при жёстком "== K" ниже это стартовая точка; если модель окажется infeasible из-за
# тесных временных окон, увеличивайте K вручную и пробуйте снова
K = min_vehicles_needed(D, Q)
M = 1e6

print(f"n={n}, Q={Q}, K={K}")

# ===== 2. Модель =====
model = ConcreteModel()

clients = range(1, n + 1)
model.N = Set(initialize=clients)
model.V = Set(initialize=range(0, n + 1))

model.ARCS = Set(initialize=[(i, j) for i in model.V for j in model.V if i != j])

model.c = Param(model.ARCS, initialize=dist_dict)
model.d = Param(model.N, initialize=D)
model.e = Param(model.N, initialize=E)
model.l = Param(model.N, initialize=L)
model.s = Param(model.N, initialize=S)
model.t = Param(model.ARCS, initialize=time_dict)
model.q = Param(initialize=Q)
model.M = Param(initialize=M)

model.x = Var(model.ARCS, domain=Binary)
model.b = Var(model.N, domain=NonNegativeReals)
model.u = Var(model.N, domain=NonNegativeReals)


def obj_rule(m):
    return sum(m.x[i, j] * m.c[i, j] for (i, j) in m.ARCS)
model.obj = Objective(rule=obj_rule, sense=minimize)


def visit_constr(m, i):
    return sum(m.x[i, j] for j in m.V if i != j) == 1
def left_constr(m, j):
    return sum(m.x[i, j] for i in m.V if i != j) == 1
def depot_visit_constr(m):
    return sum(m.x[i, 0] for i in m.N) == K
def depot_left_constr(m):
    return sum(m.x[0, j] for j in m.N) == K

def left_time_constr(m, i):
    return m.b[i] >= m.e[i]
def right_time_constr(m, i):
    return m.b[i] <= m.l[i]
def time_constr(m, i, j):
    if i == j:
        return Constraint.Skip
    return m.b[j] >= m.b[i] + m.s[i] + m.t[i, j] - m.M * (1 - m.x[i, j])

def load_constr(m, i, j):
    if i == j:
        return Constraint.Skip
    return m.u[j] >= m.u[i] + m.d[j] - m.M * (1 - m.x[i, j])
def load_bounds_constr(m, i):
    return (m.d[i], m.u[i], m.q)


model.visit_constr = Constraint(model.N, rule=visit_constr)
model.left_constr = Constraint(model.N, rule=left_constr)
model.depot_visit_constr = Constraint(rule=depot_visit_constr)
model.depot_left_constr = Constraint(rule=depot_left_constr)
model.left_time_constr = Constraint(model.N, rule=left_time_constr)
model.right_time_constr = Constraint(model.N, rule=right_time_constr)
model.time_constr = Constraint(model.N, model.N, rule=time_constr)
model.load_constr = Constraint(model.N, model.N, rule=load_constr)
model.load_bounds_constr = Constraint(model.N, rule=load_bounds_constr)

# ===== 3. Решение =====
solver = SolverFactory('cbc', executable=r'C:\Users\mikes\PycharmProjects\PythonProject1\.venv\Lib\site-packages\pulp\apis\../solverdir/cbc/win/i64/cbc.exe')
results = solver.solve(model, tee=True)

status = results.solver.termination_condition
print(f"\nStatus: {results.solver.status}, {status}")

if status == TerminationCondition.optimal:
    print("Минимальная суммарная длина маршрутов:", value(model.obj))
    for (i, j) in model.ARCS:
        if value(model.x[i, j]) > 0.5:
            print(i, '->', j)
else:
    print("Решение не найдено (infeasible/не оптимально) - "
          "попробуйте увеличить K вручную или проверьте ширину временных окон")