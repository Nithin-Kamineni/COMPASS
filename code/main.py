import argparse
from parsers import load_and_parse
import time
from OptimisationIterations import OptimisationIterations

parser = argparse.ArgumentParser()
parser.add_argument("--adder", required=True, help="Input for adder")
parser.add_argument("--logic", required=True, help="Input for logic")
parser.add_argument("--targetM", required=True, help="Input for targetM")
parser.add_argument("--timeconstant", required=True, help="Input for timeconstant")
args = parser.parse_args()

target_M = int(args.targetM)
# target_M = 17

timeconstant= int(args.timeconstant)
# timeconstant=2



# Automatically picks the right parser from the folder name
if(args.logic == "MAGIC"):
    print(f"1{args.logic}1")
    graphs = load_and_parse("data/MAGIC-NOR/")
elif(args.logic == "MAJORITY"):
    print(f"1{args.logic}1")
    graphs = load_and_parse("data/MAJORITY-NOT/")
else:
    raise ValueError("Invalid logic type. Please specify either 'MAGIC' or 'MAJORITY'.")

graphs = [graph for graph in graphs if graph["file_name"] == f"adder_{args.adder}bit.txt" or graph["file_name"] == f"add{args.adder}_MAJ-NOT.txt"]


if(len(graphs) == 0):
    raise ValueError(f"No graph found for the specified adder: {args.adder}bit. Please check the file names in the data folder.")

for file_data_map in graphs:
    print(file_data_map["file_name"], file_data_map["nodes"])
    file_name, input_nodes, output_nodes, edges, nodes = file_data_map["file_name"], file_data_map["input_nodes"], file_data_map["output_nodes"], file_data_map["edges"], file_data_map["nodes"]
      
    start_time = time.time()
    current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    print("Current Time:", current_time)
    print(f"Processing: {file_name}<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")  # Print the current file being processed
    print(f"Number of nodes: {len(nodes)}, Number of edges: {len(edges)}, target_M:{target_M}")

    K=min(200,(len(nodes)-len(input_nodes)+1)*2)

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
