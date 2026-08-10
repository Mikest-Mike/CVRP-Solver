from parser import *
from Heuristics import *

#problem=parser_cvrp_file('A-n32-k5.vrp')
problem=parser_cvrp_file('X-n1001-k43.vrp')
dist=distance_matrix_compute(problem)
demand=problem['demand']
#print(parse_solution('A-n32-k5.sol','A-n32-k5.vrp'))
#print(parse_solution('X-n1001-k43.sol','X-n1001-k43.vrp'))
solution=Nearest_Neighbors(problem,dist,demand)
print(check_solution(problem,dist,demand,solution))
#import timeit

#t = timeit.timeit(lambda: Nearest_Neighbors(problem, dist, demand), number=5)
#print(f"Среднее время: {t/5:.4f} сек")