from parser import *
from Heuristics import *
from validator import *

def trying_all_files(names):
    for name in names:
        problem = parser_cvrp_file(name+'.vrp')
        dist=distance_matrix_compute(problem)
        demand = problem['demand']
        capacity = problem['capacity']
        solution = Nearest_Neighbors(problem, dist, demand)
        solution = local_search(solution, dist, demand, capacity)
        solution_cost=check_full_sum(solution, dist)
        cost=parse_sum(name)
        gap=(100*(-cost+solution_cost)/cost)
        print('gap моего решения для файла '+ name+f'={gap}%')
    return


def trying_files_SA(names):
    for name in names:
        problem = parser_cvrp_file(name + '.vrp')
        dist = distance_matrix_compute(problem)
        demand = problem['demand']
        capacity = problem['capacity']

        solution = Nearest_Neighbors(problem, dist, demand)
        remainder = calculate_remainder(solution, demand, capacity)

        solution, score = Simulated_Annealing(solution, dist, demand, remainder, capacity)
        solution = local_search(solution, dist, demand, capacity)

        solution = normalize_solution(solution)

        info = validate_solution(
            problem,
            solution,
            dist=dist,
            expected_K=problem['K'],
            require_exact_K=True   # если хочешь сравнивать именно с k из имени
        )

        if not info['ok']:
            print(f"{name}: INVALID SOLUTION")
            for err in info['errors']:
                print("   ", err)
            continue

        bks = parse_sum(name)
        gap = 100 * (info['total_cost'] - bks) / bks
        print(f'gap моего решения для файла {name} = {gap:.2f}%')
