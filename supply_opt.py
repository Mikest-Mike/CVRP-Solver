import pulp
prob = pulp.LpProblem("Supply_optimization", pulp.LpMinimize)
y_a=pulp.LpVariable("Y_a",lowBound=0,cat='continuous')
y_b=pulp.LpVariable("Y_b",lowBound=0,cat='continuous')
x=pulp.LpVariable("X_a",cat='Binary')
prob+= 10*y_a+12*y_b+200*x
prob += y_a + y_b == 100
prob += y_b <= 60
prob += y_a <= 150 * x
prob.solve()
print(pulp.LpStatus[prob.status])
print(y_a.varValue)
print(y_b.varValue)
print(x.varValue)