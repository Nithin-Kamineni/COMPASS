# parsers.py
from abc import ABC, abstractmethod
from config import Config
import os

class GraphParser(ABC):
    @abstractmethod
    def can_parse(self, file_name: str) -> bool:
        pass
    
    @abstractmethod
    def parse(self, file_data) -> dict:
        # Returns: {input_nodes, output_nodes, edges, nodes}
        pass

class NORParser(GraphParser):
    def can_parse(self, file_name):
        return file_name.endswith(".txt")
    
    def parse(self, file_data):
        input_nodes = []
        output_nodes = []
        edges = []
        all_nodes = set()

        for line in file_data:
            tokens = line.strip().split()
            if not tokens:
                continue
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

        return {
            "input_nodes": input_nodes,
            "output_nodes": output_nodes,
            "edges": edges,
            "nodes": list(all_nodes)
        }

class MAJNOTParser(GraphParser):
    def can_parse(self, file_name):
        return file_name.endswith(".txt")
    
    def parse(self, file_data):
        input_nodes = []
        output_nodes = []
        edges = []
        all_nodes = set()

        for line in file_data:
            tokens = line.strip().split()
            if not tokens:
                continue
            if tokens[0] == "Inputs":
                input_nodes = list(map(int, tokens[1:]))
            elif tokens[0] == "Outputs":
                output_nodes = list(map(int, tokens[1:]))
            elif tokens[0] == "NOT":
                input_node = int(tokens[1])
                output_node = int(tokens[2])
                edges.append((input_node, output_node))
            elif tokens[0].startswith("MAJ"):
                fan_in = [int(t) for t in tokens[1:-1] if not t.startswith("constant")]
                fan_out = int(tokens[-1])
                for input_node in fan_in:
                    edges.append((input_node, fan_out))

        for i, o in edges:
            all_nodes.add(i)
            all_nodes.add(o)

        return {
            "input_nodes": input_nodes,
            "output_nodes": output_nodes,
            "edges": edges,
            "nodes": list(all_nodes)
        }

# Registry
PARSERS = {
    "MAGIC-NOR-Parser":NORParser(), 
    "MAJORITY-NOT-Parser":MAJNOTParser()
    }

cfg = Config()
INCLUDE_FILES = cfg.INCLUDE_FILES

def load_and_parse(file_path: str, start_index: int = 0, end_index: int = None):
    """
    Main entry point. Given a directory path, infers the parser from the
    folder name, parses all valid files, and returns a list of graph dicts.
    
    Args:
        file_path:   Path to directory containing netlist .txt files
        start_index: First file to process (after sorting) — default 0
        end_index:   Last file to process, exclusive — default None (all files)
    
    Returns:
        List of dicts with keys: file_name, input_nodes, output_nodes, edges, nodes
    """
    # 1. Infer logic style and get the right parser from the folder name
    normalized = os.path.normpath(file_path)
    logic_style = os.path.basename(normalized)

    parser_key = logic_style+"-Parser"
    parser = PARSERS[parser_key]

    # 2. Traverse directory and build processing queue
    all_files = os.listdir(file_path)
    processing_queue = []
    for file_name in all_files:
        # (Optional) Filtering unwanted files from the processing_queue
        if file_name not in INCLUDE_FILES and INCLUDE_FILES:
            continue
        if parser.can_parse(file_name):
            processing_queue.append(file_name)

    # 3. Sort consistently (short names first, then alphabetical)
    processing_queue.sort(key=lambda x: (len(x), x))

    # 4. Parse each file
    results = []
    for i, file_name in enumerate(processing_queue):
        full_path = os.path.join(file_path, file_name)
        with open(full_path, "r") as f:
            file_data = f.readlines()

        # print(f"  [{i+1}/{len(processing_queue)}] Parsing: {file_name}")
        parsed = parser.parse(file_data)
        parsed["file_name"] = file_name  # attach file name to result
        results.append(parsed)

    return results
        

    # raise ValueError(f"No parser found for {file_name}")