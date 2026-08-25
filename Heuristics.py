import random
import copy
from metrics import *
import random
import numpy as np


def Nearest_Neighbors_for_vehicle(problem,dist,demand,unvisited):
    result=[]
    capacity=problem['capacity']
    cur = 0
    cur_n = 0
    while True:
        cur_dem=0
        min_dist=100000
        for j in unvisited:
            if demand[j]<=capacity and dist[cur,j]<=min_dist:
                min_dist=dist[cur,j]
                cur_n = j
                cur_dem=demand[j]
        if cur_n!=cur:
            capacity-=cur_dem
            cur=cur_n
            result.append(cur_n)
            unvisited.remove(cur)
        else:
            break
    return result

def Nearest_Neighbors(problem,dist,demand):
    dim=problem['dimension']
    result={}
    unvisited=set(range(1,dim))
    i=1
    while unvisited:
        cur_route=Nearest_Neighbors_for_vehicle(problem,dist,demand,unvisited)
        result[i]=cur_route
        i+=1
    return result


def check_solution(problem,dist,demand,solution):
    total_cost=0
    for j in solution:
        cur_pos=0
        capacity=problem['capacity']
        for i in solution[j]:
            total_cost+=dist[cur_pos,i]
            cur_pos=i
            capacity-=demand[cur_pos]
        total_cost+=dist[cur_pos,0]
        if capacity<0:
            print('The solution is wrong, because the capacity is less than 0')
    return total_cost


def two_opt(route, dist):
    route = [0] + route + [0]
    improved = True
    while improved:
        improved = False
        for i in range(len(route) - 3):
            for j in range(i + 2, len(route) - 1):
                a, b, c, d = route[i], route[i+1], route[j], route[j+1]
                if dist[a, b] + dist[c, d] > dist[a, c] + dist[b, d] + 1e-9:
                    route[i+1:j+1] = reversed(route[i+1:j+1])
                    improved = True
    return route[1:-1]


def Two_opt(solution, dist):
    for i in solution:
        solution[i] = two_opt(solution[i], dist)
    return solution


def calculate_remainder(solution,demand,capacity):
    remainder={}
    for idx in solution.keys():
        total_demand=0
        for pos in solution[idx]:
            total_demand+=demand[pos]
        remainder[idx]=capacity-total_demand
    return remainder


def Relocate(solution,dist,demand,remainder):
    for idx in solution.keys():
        solution[idx] = [0] + solution[idx] + [0]
    improved = True
    while improved:
        improved = False
        for i in solution:
            route=solution[i]
            for j in range(1,len(route)-1):
                if route[j-1]==route[j+1]:
                    delta=-dist[route[j-1],route[j]]-dist[route[j],route[j+1]]
                else:
                    delta=dist[route[j-1],route[j+1]]-dist[route[j-1],route[j]]-dist[route[j],route[j+1]]
                the_best_cost=1e10
                the_best_route=None
                the_best_pos=None
                the_best_idx=None
                if delta<0:
                    for r1 in solution:
                        idx=r1
                        r1=solution[r1]
                        for pos1 in range(1,len(solution[idx])-1):
                            if r1[pos1-1]==route[j] or route[j]==r1[pos1]:
                                continue
                            insert_cost=dist[r1[pos1-1],route[j]]+dist[route[j],r1[pos1]]-dist[r1[pos1-1],r1[pos1]]
                            if insert_cost<-delta and insert_cost<the_best_cost and remainder[idx]>=demand[route[j]]:
                                the_best_cost=insert_cost
                                the_best_route=r1
                                the_best_pos=pos1
                                the_best_idx=idx
                if the_best_route:
                    if the_best_idx != i:
                        remainder[the_best_idx] -= demand[route[j]]
                        remainder[i] += demand[route[j]]
                    if the_best_idx == i and the_best_pos > j:
                        the_best_pos -= 1
                    client = solution[i].pop(j)
                    solution[the_best_idx].insert(the_best_pos, client)
                    improved = True
                    break
            if improved:
                break
    for idx in solution:
        solution[idx]=solution[idx][1:-1]
    return solution


def local_search(solution, dist, demand, capacity):
    changed = True
    while changed:
        changed = False
        before = check_full_sum(solution, dist)
        solution = Relocate(solution, dist, demand, calculate_remainder(solution, demand, capacity))
        solution = Two_opt(solution, dist)
        after = check_full_sum(solution, dist)
        if after < before - 1e-6:
            changed = True
    return solution


def relocate_neighbor(solution, dist, demand, remainder):
    route1_key = random.choice(list(solution.keys()))
    route1 = solution[route1_key]
    if len(route1) == 0:
        return None, 0
    pos1 = random.randrange(len(route1))
    client = route1[pos1]
    prev1 = route1[pos1-1] if pos1 > 0 else 0
    next1 = route1[pos1+1] if pos1 < len(route1)-1 else 0
    if prev1 == next1:
        delta_remove = -dist[prev1, client] - dist[client, next1]
    else:
        delta_remove = dist[prev1, next1] - dist[prev1, client] - dist[client, next1]

    route2_key = random.choice(list(solution.keys()))
    route2 = solution[route2_key]
    pos2 = random.randrange(len(route2) + 1)

    if route1_key == route2_key and pos2 in (pos1, pos1 + 1):
        return None, 0

    if remainder[route2_key] < demand[client] and route1_key != route2_key:
        return None, 0

    prev2 = route2[pos2-1] if pos2 > 0 else 0
    next2 = route2[pos2] if pos2 < len(route2) else 0
    if prev2 == next2:
        delta_insert = dist[prev2, client] + dist[client, next2]
    else:
        delta_insert = dist[prev2, client] + dist[client, next2] - dist[prev2, next2]

    delta = delta_remove + delta_insert
    move = (route1_key, pos1, route2_key, pos2, client)
    return move, delta


def apply_relocate(solution, move):
    route1_key, pos1, route2_key, pos2, client = move
    solution[route1_key].pop(pos1)
    insert_pos = pos2 - 1 if (route1_key == route2_key and pos2 > pos1) else pos2
    solution[route2_key].insert(insert_pos, client)


def two_opt_neighbour(solution, dist):
    route_id = random.choice(list(solution.keys()))
    route = [0] + solution[route_id] + [0]
    if len(route) < 5:
        return None, 0
    pos1 = random.randrange(len(solution[route_id])-1)
    pos2 = random.randrange(pos1+2, len(route)-1)
    a, b, c, d = route[pos1], route[pos1+1], route[pos2], route[pos2+1]
    delta = dist[a, c] + dist[b, d] - dist[a, b] - dist[c, d]
    move = (route_id, pos1, pos2)
    return move, delta


def apply_two_opt(solution, move):
    route_id, pos1, pos2 = move
    solution[route_id][pos1:pos2] = reversed(solution[route_id][pos1:pos2])


def estimate_start_temperature(solution, dist, demand, remainder):
    deltas = []
    for _ in range(100):
        move, delta = relocate_neighbor(solution, dist, demand, remainder)
        if move is not None and delta > 0:
            deltas.append(delta)
    mean_delta = sum(deltas) / len(deltas) if len(deltas) > 0 else 0
    T0 = -mean_delta / np.log(0.8)
    return T0


def Simulated_Annealing(solution, dist, demand, remainder, capacity, T=None, t_min=None, alpha=0.995, num_iters=None):
    best_solution = copy.deepcopy(solution)
    best_score = check_full_sum(solution, dist)
    cur_score = best_score

    if T is None:
        T = estimate_start_temperature(solution, dist, demand, remainder)
    if t_min is None:
        t_min = T * 1e-4
    if num_iters is None:
        num_iters = min(sum(len(route) for route in solution.values()) * 10, 3000)

    while T > t_min:
        for i in range(num_iters):
            choice = random.choice(['two_opt_neighbour', 'relocate_neighbor'])
            if choice == 'two_opt_neighbour':
                move, delta = two_opt_neighbour(solution, dist)
                apply_fn = apply_two_opt
            else:
                move, delta = relocate_neighbor(solution, dist, demand, remainder)
                apply_fn = apply_relocate

            if move is None or delta == 0:
                continue

            if delta < 0:
                apply_fn(solution, move)
                cur_score += delta
                if choice == 'relocate_neighbor':
                    remainder = calculate_remainder(solution, demand, capacity)
                if cur_score < best_score:
                    best_solution = copy.deepcopy(solution)
                    best_score = cur_score
            else:
                prob = np.exp(-delta / T)
                rand_prob = random.random()
                if rand_prob < prob:
                    apply_fn(solution, move)
                    cur_score += delta
                    if choice == 'relocate_neighbor':
                        remainder = calculate_remainder(solution, demand, capacity)
        T *= alpha

    return best_solution, best_score

    
