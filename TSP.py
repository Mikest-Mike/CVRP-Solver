import pulp

# Данные
N = 4
cities = range(1, N + 1)
# Матрица расстояний (симметричная)
dist = {
    (1,2): 10, (1,3): 15, (1,4): 20,
    (2,1): 10, (2,3): 35, (2,4): 25,
    (3,1): 15, (3,2): 35, (3,4): 30,
    (4,1): 20, (4,2): 25, (4,3): 30,
}

model = pulp.LpProblem("TSP", pulp.LpMinimize)

# 1. Переменные x[i,j] - бинарные (едем из i в j или нет)
x = {(i,j): pulp.LpVariable(f"x_{i}_{j}", cat='Binary')
     for i in cities for j in cities if i != j}

# 2. Вспомогательные переменные u[i] для MTZ
# Подсказка: u[i] - непрерывная, от 1 до N
u = {i: pulp.LpVariable(f"u_{i}", lowBound=1, upBound=N, cat='Continuous')
     for i in cities}

# 3. Целевая функция - ЗАПОЛНИ
obj=0
for i in cities:
    for j in cities:
        if i!=j:
            obj+= x[(i,j)]*dist[(i,j)]
model += obj

# 4. Ограничения выезда (из каждого города ровно 1 раз)
for i in cities:
    model += pulp.lpSum(x[i,j] for j in cities if i != j) == 1

# 5. Ограничения въезда (в каждый город ровно 1 раз) - ЗАПОЛНИ
for j in cities:
    model += pulp.lpSum(x[i,j] for i in cities if i != j) == 1

# 6. MTZ ограничения - ЗАПОЛНИ
for i in cities:
    for j in cities:
        if i != j and i != 1 and j != 1:
            model += u[i]- u[j] + N*x[(i,j)] <= N-1

# Решение
model.solve(pulp.PULP_CBC_CMD(msg=0))

print(f"Статус: {pulp.LpStatus[model.status]}")
print(f"Длина маршрута: {pulp.value(model.objective)}")

# Печатаем маршрут
route = {}
for i in cities:
    for j in cities:
        if i != j and x[i,j].varValue == 1:
            route[i] = j

# Восстанавливаем порядок городов
current = 1
path = [1]
while route[current] != 1:
    current = route[current]
    path.append(current)
path.append(1)
print(f"Маршрут: {' → '.join(map(str, path))}")