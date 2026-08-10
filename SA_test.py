
n = 50  # предметов
m = 5  # контейнеров
W = 100  # вместимость каждого контейнера

# Генерация данных
import random
random.seed(42)
w = [random.randint(5, 30) for _ in range(n)]
c = [random.randint(10, 100) for _ in range(n)]
from pulp import *

# Модель
prob = LpProblem("MultiKnapsack", LpMaximize)

# Переменные: x[i][j] = 1, если предмет i в контейнере j
x = [[LpVariable(f"x_{i}_{j}", cat='Binary')
      for j in range(m)] for i in range(n)]

# Целевая функция
prob += lpSum(c[i] * x[i][j] for i in range(n) for j in range(m))

# Ограничения:
# 1. Каждый предмет максимум в одном контейнере
for i in range(n):
    prob += lpSum(x[i][j] for j in range(m)) <= 1

# 2. Вместимость контейнеров
for j in range(m):
    prob += lpSum(w[i] * x[i][j] for i in range(n)) <= W

# Решение
prob.solve(PULP_CBC_CMD(msg=0, timeLimit=60))
print(LpStatus[prob.status])
