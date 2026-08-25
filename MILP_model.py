from pyomo.environ import *
from parser import *


name = 'A-n32-k5'
problem = parser_cvrp_file(name + '.vrp')
dist = distance_matrix_compute(problem)
demand = problem['demand']
capacity = problem['capacity']
dimension=problem['dimension']
K=problem['K']

model = ConcreteModel()

model.I=Set(initialize=range(0,dimension))
model.J=Set(initialize=range(1,dimension))
model.C=Param(model.I,model.I,initialize={(i,j):dist[i,j] for i in range(0,dimension) for j in range(0,dimension) if i!=j})
model.D=Param(model.I,initialize={i: demand[i] for i in range(0,dimension)})
model.Q=Param(initialize=capacity)
model.K=Param(initialize=K)

def u_bounds(model, i):
    return (model.D[i], model.Q)

model.U = Var(model.J, bounds=u_bounds)
model.X=Var(model.I,model.I, domain=Binary)

model.obj=Objective(expr=sum(model.C[i,j]*model.X[i,j] for i in model.I for j in model.I if i!=j),sense=minimize)

def constraint_left_rule(model,i):
    return sum(model.X[i,j] for j in model.I if i!=j) == 1
def constraint_visit_rule(model,j):
    return sum(model.X[i,j] for i in model.I if i!=j) == 1
def MTZ_constr(model, i, j):
    if i == j:
        return Constraint.Skip
    return model.U[j] >= model.U[i] + model.D[j] - model.Q*(1 - model.X[i, j])

model.visit_constr = Constraint(model.J,rule=constraint_visit_rule)
model.left_constr = Constraint(model.J,rule=constraint_left_rule)
model.depot_left_constr = Constraint(expr=sum(model.X[0,j] for j in model.I if j!=0)==model.K)
model.depot_visit_constr = Constraint(expr=sum(model.X[i,0] for i in model.I if i!=0)==model.K)
model.MTZ_constr = Constraint(model.J,model.J,rule=MTZ_constr)

solver = SolverFactory('cbc', executable=r'C:\Users\mikes\PycharmProjects\OPT\.venv\Lib\site-packages\pulp\solverdir\cbc\win\i64\cbc.exe')
result = solver.solve(model, tee=True)

print(result.solver.status, result.solver.termination_condition)
print(value(model.obj))

for i in model.I:
    for j in model.I:
        if i != j and value(model.X[i,j]) > 0.5:
            print(i, '->', j)