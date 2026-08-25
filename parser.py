def parser_cvrp_file(name):
    with open(name) as f:
        result = {'dimension':None,'capacity':None,'node_coord':{},'demand':{},'K':None}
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
        k = int(name[:-4].split('-k')[-1])
        result['K']=k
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

def parse_sum(name):
    with open(name+'.sol') as f:
        for line in f:
            if line.startswith('Cost'):
                return int(line.split()[-1])
    return 'Cost not found'