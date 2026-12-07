import math
import pulp
import os
import networkx as nx
import matplotlib.pyplot as plt
from collections import deque
import time
from multiprocessing import Pool
from collections import OrderedDict

class OrderedSet:
    def __init__(self, iterable=None):
        self._dict = OrderedDict()
        if iterable is not None:
            for item in iterable:
                self.add(item)

    def add(self, item):
        self._dict[item] = None

    def discard(self, item):
        self._dict.pop(item, None)

    def __contains__(self, item):
        return item in self._dict

    def __iter__(self):
        return iter(self._dict)

    def __len__(self):
        return len(self._dict)

    def __repr__(self):
        return f"OrderedSet({list(self._dict.keys())})"

    def pop(self, last=True):
        if not self._dict:
            raise KeyError("pop from an empty OrderedSet")
        key, _ = self._dict.popitem(last=last)
        return key

    def clear(self):
        self._dict.clear()

def is_one(value, tol=1e-5):
    if(value==None):
        return False
    return math.isclose(value, 1.0, abs_tol=tol)

print("Available solvers:", pulp.listSolvers())

def MILPOptimalPath(edges, input_nodes, output_nodes, nodes, K, timeLimit, preMap={}, timeSteps=0, target_M=50):
    # T = len(nodes) - len(input_nodes)  # Number of time steps equals the number of nodes
    T = timeSteps

    # Create the MILP problem instance
    prob = pulp.LpProblem("Memory_Minimization", pulp.LpMinimize)

    # node_process_count = 0
    # Initialize decision variables X (binary for first K steps, continuous after), Z, M, and C
    X = {}
    Z = {}
    print("T1:",T)
    for i in nodes:
        node_process_count = 0
        for t in range(T):
            if t <= K//2:
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, cat="Binary")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, cat="Continuous")
                node_process_count+=1
            elif K//2 < t <= K//2 + (K//2)//5:
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, cat="Binary")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, cat="Continuous")
                node_process_count+=min(5,timeSteps-node_process_count)
                if(node_process_count==timeSteps):
                    break
            elif(node_process_count>=K):
                node_process_count+=min(5,timeSteps-node_process_count)
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, upBound=1, cat="Continuous")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, upBound=1, cat="Continuous")
                if(node_process_count==timeSteps):
                    break
            

    T = t+1
    print("T2:",T)

    for i in nodes:
        for t in range(T):
            if(f"X{i},{t}" in preMap):
                prob += X[(i, t)] == preMap[f"X{i},{t}"]
            if(f"Z{i},{t}" in preMap):
                prob += Z[(i, t)] == preMap[f"Z{i},{t}"]
            
    M = pulp.LpVariable("M", lowBound=0, cat="Continuous")
    C = pulp.LpVariable.dicts("C", [t for t in range(T)], lowBound=0, cat="Continuous")

    # Objective function: minimize the maximum memory M
    prob += M, "Objective"

    # Memory usage constraints
    for t in range(T):
        mem_sum = 0
        for i in nodes:
            if i not in input_nodes:
                if t > 0 and t <= K//2:
                # if t > 0 and t <= K:
                    mem_sum += X[(i, t)] - Z[(i, t - 1)]
                # else:
                #     mem_sum += X[(i, t)]  # No Z term for t = 0
        prob += mem_sum <= C[t]
        prob += C[t] <= M  # C^t should be less than or equal to max memory M

    # Precedence constraints for the DAG
    for (i, j) in edges:
        for t in range(T):
            prob += X[(j, t)] <= X[(i, t)]
            prob += Z[(i, t)] <= X[(j, t)]

    # Monotonicity of active nodes
    for i in nodes:
        for t in range(T - 1):
            prob += X[(i, t + 1)] >= X[(i, t)]
            prob += Z[(i, t + 1)] >= Z[(i, t)]

    # Activation constraints: Ensure exactly one new node becomes active at each time step until K//2 steps
    for t in range(T - 1):
        if(t<=(K//2)):
        # if(t<T-6):
            prob += pulp.lpSum([X[(i, t + 1)] - X[(i, t)] for i in nodes]) == 1
            # print("not min", 1)
        else:
            prob += pulp.lpSum([X[(i, t + 1)] - X[(i, t)] for i in nodes]) == min(5, timeSteps-t)
            # if(T-t+1)
            print("min(5, timeSteps-t):", min(5, timeSteps-t), "timeSteps:",timeSteps, "t:",t)

    # Z_i^t can only be 1 if X_i^t has been processed
    for i in nodes:
        for t in range(T):
            prob += Z[(i, t)] <= X[(i, t)]

    # Ensure input nodes are ready from timestep 0
    if(preMap=={}):
        for i in input_nodes:
            prob += X[(i, 0)] == 1
            
    # time_limit_in_seconds = 60*60
    # time_limit_in_seconds = 60*60
    current_M = 100
    previous_M = 100
    flag_m = 0
    print("time_limit_in_seconds",timeLimit)
    while current_M > target_M:
        # Remove existing upper bound constraint if it exists
        constraint_name = f"UpperBound_M_{current_M}"
        if constraint_name in prob.constraints:
            prob.constraints.pop(constraint_name)
        
        # Set a new upper bound for M
        prob += M <= current_M - 1, constraint_name
        
        # Solve the problem with the current upper bound
        prob.solve(pulp.CPLEX_CMD(msg=False, timeLimit=timeLimit))
        # prob.solve()
        
        # Update current_M to the new optimized value if a solution is found
        current_M = pulp.value(M)
        if(previous_M==current_M):
            flag_m+=1
            if(flag_m==2):
                break
        else:
            flag_m=0
        previous_M = current_M
        
        print("current_M:",current_M, T)
        current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        print("Current Time:", current_time)
        # target_M = 24
        if current_M is None or current_M <= target_M:
        # if current_M is None:
            break  # Stop if solution meets or is below target_M
    
    return prob,M,C,X,Z

def OptimisationIterations(edges, input_nodes, output_nodes, nodes, K, timeLimit, target_M, debug=False):
    preMap = {}
    prevMap = {}
    
    processedNodes = OrderedSet([]) #processed nodes
    
    releasedOrderedSet = OrderedSet([])
    
    timeSteps = len(nodes) - len(input_nodes)+1 # Number of time steps equals the number of nodes
    minMem = 0

    stepMaps = []
    
    # Iteratively solve for K-step intervals
    for iteration in range(math.ceil(timeSteps / (K//2))+1):
        print("Timesteps:", timeSteps, "K:", K)
        startTimeiteration = time.time()
        prob,M,C,X,Z = MILPOptimalPath(edges, input_nodes, output_nodes, nodes, K, preMap = preMap, timeSteps = timeSteps, timeLimit = timeLimit, target_M=target_M)
        # debug = False

        print("duration of the iteration:",iteration, "Duration:",time.time() - startTimeiteration)
        if(pulp.value(M)!=None):
            minMem = max(pulp.value(M), minMem)

        if debug:
            # print(preMap, timeSteps)
            print(f"Iteration {iteration + 1}: Minimum memory required: {pulp.value(M)}")
            # for t in range(timeSteps):
            for t in range(min(timeSteps,K//2)):
                for i in nodes:
                    print(f"X_{i}_{t}: {pulp.value(X[(i, t)])}, Z_{i}_{t}: {pulp.value(Z[(i, t)])}")
                print(f"C_{t}: {pulp.value(C[t])}")
                print("---------------")
    
        
        print("(K//2)+1,timeSteps",(K//2)+1,timeSteps, C.keys())
        # Store values for the Kth timestep for the next iteration
        for t in range(min((K//2)+1,timeSteps)):
            stepMap = {"MemSteps":None, "Processed":None, "Released":[]}
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)]))):  # Only fix nodes that have been set to 1
                    preMap[f"X{i},{0}"] = 1
                    processedNodes.add(i)
                if(is_one(pulp.value(Z[(i, t)]))):  # Only fix nodes that have been set to 1
                    preMap[f"Z{i},{0}"] = 1
                    processedNodes.add(i)
                    
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)])) and f"X{i}" not in prevMap):
                    stepMap["Processed"] = str(i)
                if(is_one(pulp.value(Z[(i, t)])) and f"Z{i}" not in releasedOrderedSet):
                    stepMap["Released"].append(i)
                    releasedOrderedSet.add(f"Z{i}")

            prevMap = {}
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)]))):
                    prevMap[f"X{i}"] = 1
                
            stepMap["MemSteps"] = pulp.value(C[t])
            # stepMap["MemSteps"] = pulp.value(M)

            if(stepMap["Processed"] and int(stepMap["Processed"]) not in input_nodes):            
                print("CAME HERE if")
                stepMaps.append(stepMap)
            print(stepMap)
            print("preMap.keys():",[keynode for keynode in preMap.keys() if keynode[0]=="X"])
                    
        timeSteps = len(nodes)
        for key in preMap:
            if(key[0]=="X"):
                timeSteps = timeSteps - 1
        timeSteps = timeSteps + 1 #starting step will not process
    return processedNodes, minMem, stepMaps

def load_files(file_path):
    txt_files = [f for f in os.listdir(file_path) if f.endswith('.txt') and not f.startswith('results')]
    txt_files.sort(key=lambda x: (len(x), x))
    
    file_contents = []
    for file_name in txt_files:
        with open(os.path.join(file_path, file_name), 'r') as file:
            file_contents.append(file.readlines())
    
    return txt_files, file_contents

def parse_graph(file_data):
    input_nodes = []
    output_nodes = []
    edges = []
    all_nodes = set()

    for line in file_data:
        tokens = line.strip().split()
        if tokens[0] == "Inputs":
            input_nodes = list(map(int, tokens[1:]))
        elif tokens[0] == "Outputs":
            output_nodes = list(map(int, tokens[1:]))
        elif tokens[0] == "NOT":
            input_node = int(tokens[1])
            output_node = int(tokens[2])
            edges.append((input_node, output_node))
        elif tokens[0].startswith("NOR"):
            fan_in = list(map(int, tokens[1:-1]))
            fan_out = int(tokens[-1])
            for input_node in fan_in:
                edges.append((input_node, fan_out))
                
    for i, o in edges:
        all_nodes.add(i)
        all_nodes.add(o)

    return input_nodes, output_nodes, edges, list(all_nodes)

def process_file(args):
    file_name, file_data = args
    input_nodes, output_nodes, edges, nodes = parse_graph(file_data)
    return file_name, edges, input_nodes, output_nodes, nodes

# # Define the DAG graph structure with edges (i, j) meaning node i precedes node j
# edges = [(1, 3), (1, 4), (2, 4), (2, 5), (3, 6), (4, 6), (5, 7), (6, 7), (7, 8), (8, 9)]
# input_nodes = [1, 2]
# output_nodes = [9]
# nodes = [1, 2, 3, 4, 5, 6, 7, 8, 9]
# K = 3  # Number of timesteps to keep binary before relaxing to continuous
# OptimisationIterations(edges, input_nodes, output_nodes, nodes, K, True)

# Step 1: Read all the .txt files in the specified directory
file_path = 'data/Netlist_revlib_2'
file_path = 'data'
# file_path = 'test'
txt_files, file_contents = load_files(file_path)
file_data_pairs = [(txt_files[i], file_contents[i]) for i in range(len(txt_files))] # Arrange the file names and file contents in a list

# Step 2: Read each file and store the contents in a list
file_content_maps_lst = []
for i in range(len(file_data_pairs)):
    file_name, edges, input_nodes, output_nodes, nodes = process_file(file_data_pairs[i])
    file_content_maps_lst.append({
        "file_name": file_name, 
        "edges": edges, 
        "input_nodes": input_nodes, 
        "output_nodes": output_nodes, 
        "nodes": nodes
    })

file_content_maps_lst.sort(key = lambda x:(len(x["file_name"]), x["file_name"]))

# 1-15 = 49211543, 
# 16-20 = 49211547, 
# 21-25 = 49211550, 
# 26-30 = 49211551
# 31 -32 = 49211605
# test - 49212827, 49212960,49231557
# ind = 1
# endInd = 18
# 17 - 18 - 49585292, 49586183
# 21 - 49751112
# 22 - 49751112
# 23 - 49751425
# 24 - 49756461
# 25 - 49756461
# 26 - 49756395
# print(file_content_maps_lst)
ind = 15
endInd = ind+1
file_content_maps_lst = file_content_maps_lst[ind:endInd]

#no logs 49535157

#logs 49535175

# Problem input parameter
K = 5

# Define a function to process a single problem
def process_single_problem(file_data_map):
    
    # Parse the graph from the file data
    file_name, input_nodes, output_nodes, edges, nodes = file_data_map["file_name"], file_data_map["input_nodes"], file_data_map["output_nodes"], file_data_map["edges"], file_data_map["nodes"]
    
    target_M_map = {
    "c17.txt": 30,
    "c432.txt": 40,
    "c499.txt": 50,
    "c1355.txt": 50,
    "c1908.txt": 50,
    "c2670.txt": 120,
    "c3540.txt": 140,
    "c5315.txt": 140,
    "c6288.txt": 120,
    "c7552.txt": 140
    }

    if(file_name not in target_M_map):
        target_M = 10
    else:
        target_M = target_M_map[file_name]

    # Record start time
    start_time = time.time()
    current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    print("Current Time:", current_time)
    print(f"Processing: {file_name}<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")  # Print the current file being processed
    print(f"Number of nodes: {len(nodes)}, Number of edges: {len(edges)}, target_M:{target_M}")

    # K=len(nodes)-len(input_nodes)+1
    K = 100
    # K = 20

    if(K<=100):
        timeconstant = 2
    else:
        timeconstant = (K/100)

    # Execute the MILP optimization function
    processedNodes, minMem, processSteps = OptimisationIterations(edges, input_nodes, output_nodes, nodes, K, target_M=target_M, debug=True, timeLimit = 60*60*timeconstant)
    
    # Record end time and calculate duration
    duration = time.time() - start_time
    print(f"Duration: {duration:.2f} seconds")
    print(f"Minimum memory required: {minMem}")
    print(f"Processed Nodes: {processedNodes}")
    unprocessed_remaining_nodes = set(nodes) - set(processedNodes)
    print(f"Unprocessed remaining nodes:",unprocessed_remaining_nodes)
    print('-----------------------')

    print("Single result:",{
        "file_name": file_name,
        "input_nodes": input_nodes,
        "output_nodes": output_nodes,
        "edges": edges,
        "nodes": nodes,
        "minMem": minMem,
        "processedNodesOrder": processedNodes,
        "UnprocessedNodes":unprocessed_remaining_nodes,
        "processSteps":processSteps,
        "duration": duration
    })

    # Return results as a dictionary
    return {
        "file_name": file_name,
        "input_nodes": input_nodes,
        "output_nodes": output_nodes,
        "edges": edges,
        "nodes": nodes,
        "minMem": minMem,
        "processedNodesOrder": processedNodes,
        "UnprocessedNodes":unprocessed_remaining_nodes,
        "processSteps":processSteps,
        "duration": duration
    }

results = []  # List to store the result of each problem
with Pool(processes=1) as pool:  # Adjust the number of processes based on available CPU cores (Pool to parallelize)
    results = pool.map(process_single_problem, file_content_maps_lst)

print("$$$$$results$$$$$",results)