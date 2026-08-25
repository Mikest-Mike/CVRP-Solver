def parser_cvrp_file(name):
    with open(name) as f:
        result = {'dimension':None,'capacity':None,'node_coord':{},'demand':{}}
        cur=''
        for line in f:
            if line.startswith('NAME') or line.startswith('COMMENT') or line.startswith('TYPE') or line.startswith('EDGE_WEIGHT_TYPE'):
                continue
            if line.startswith('DIMENSION'):
                result['dimension']=int(line.split()[-1])
                continue
            if line.startswith('CAPACITY'):
                result['capacity']=int(line.split()[-1])
                continue
            if line.startswith('DEPOT_SECTION'):
                break
            if line.strip() == 'NODE_COORD_SECTION':
                cur='node_coord'
                continue
            if line.strip()=='DEMAND_SECTION':
                cur='demand'
                continue
            if cur=='node_coord':
                parts=line.split()
                result[cur][int(parts[0])]=(int(parts[1]), int(parts[2]))
                continue
            if cur=='demand':
                parts=line.split()
                result[cur][int(parts[0])-1]=(int(parts[1]))
                continue
        return result
def distance_matrix_compute(problem):
    costs = {}
    nodes = range(1, problem['dimension'] + 1)
    for i in nodes:
        for j in nodes:
            if i >= j:
                continue
            x_i, y_i = problem['node_coord'][i]
            x_j, y_j = problem['node_coord'][j]
            d=round(((x_i - x_j) ** 2 + (y_i - y_j) ** 2) ** 0.5)
            costs[(i-1, j-1)] = d
            costs[(j-1,i-1)] = d
    return costs
#problem=parser_cvrp_file('A-n32-k5.vrp')
problem=parser_cvrp_file('X-n1001-k43.vrp')
dist=distance_matrix_compute(problem)
demand=problem['demand']
def parse_solution(name_sol,name_vrp):
    sum_=0
    with open(name_sol) as f:
        dist = (distance_matrix_compute(parser_cvrp_file(name_vrp)))
        for line in f:
            cur=0
            if line.startswith('Route'):
                routes=[int(x) for x in line.split()[2:]]
                for j in routes:
                    sum_+=dist[cur,j]
                    cur=j
                sum_+=dist[cur,0]
                continue
            if line.startswith('Cost') and sum_==int(line.split()[-1]):
                return 'solution is right'
            else:
                return f'smth went wrong, the value is {sum_}'
#print(parse_solution('A-n32-k5.sol','A-n32-k5.vrp'))
print(parse_solution('X-n1001-k43.sol','X-n1001-k43.vrp'))
def Nearest_Neighbors_for_vehicle(problem,dist,demand,visited_clients):
    result=[]
    capacity=problem['capacity']
    cur = 0
    cur_n = 0
    while True:
        cur_dem=0
        min_dist=100000
        for j in range(1,problem['dimension']):
            if demand[j]<=capacity and j not in result and j not in visited_clients:
                if dist[cur,j]<=min_dist:
                    min_dist=dist[cur,j]
                    cur_n = j
                    cur_dem=demand[j]
        if cur_n!=cur:
            capacity-=cur_dem
            cur=cur_n
            result.append(cur_n)
        else:
            break
    return result
def Nearest_Neighbors(problem,dist,demand):
    dim=problem['dimension']
    result={}
    total_res=[]
    i=1
    while len(total_res)<dim-1:
        cur_route=Nearest_Neighbors_for_vehicle(problem,dist,demand,total_res)
        total_res.extend(cur_route)
        result[i]=cur_route
        i+=1
    return result
solution=Nearest_Neighbors(problem,dist,demand)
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
print(check_solution(problem,dist,demand,solution))
import timeit

t = timeit.timeit(lambda: Nearest_Neighbors(problem, dist, demand), number=5)
print(f"Среднее время: {t/5:.4f} сек")