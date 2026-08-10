import pulp
obj=range(1,6)
B=24
model=pulp.LpProblem('mini-task', pulp.LpMaximize)
P={1:14,2 : 16,3 : 10,4: 11,5: 20}
C={1:8,2:10,3:6,4:7,5:11}
X={ i :pulp.LpVariable(f'X_{i}', cat='Binary') for i in obj}
model += pulp.lpSum(X[i]*P[i] for i in obj)
model += pulp.lpSum(X[i]*C[i] for i in obj)<=B
model.writeLP('model.lp')
model.solve(pulp.PULP_CBC_CMD(msg=0,timeLimit=30,gapRel=0.02,threads=4))
print(pulp.value(model.objective))
print(pulp.LpStatus[model.status])
print([i for i in obj if X[i].varValue>0.5])
model_B=pulp.LpProblem('mini-task', pulp.LpMaximize)
X={ i :pulp.LpVariable(f'X_{i}', cat='Binary') for i in obj}
model_B += pulp.lpSum(X[i]*P[i] for i in obj)
model_B += pulp.lpSum(X[i]*C[i] for i in obj)<=B
model_B += pulp.lpSum(X[i] for i in obj)>=4
model_B.solve(pulp.PULP_CBC_CMD(msg=0,timeLimit=30,gapRel=0.02,threads=4))
print(pulp.value(model_B.objective))
print(pulp.LpStatus[model_B.status])
print([i for i in obj if X[i].varValue>0.5])
