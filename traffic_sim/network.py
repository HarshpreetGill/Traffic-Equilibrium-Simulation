import networkx as nx

class TrafficNetwork:
    def __init__(self):
        self.graph = nx.DiGraph()
        # Edge data will store:
        # 'a': coefficient for x (flow)
        # 'b': constant latency
        # 'flow': current number of agents on this edge
        # 'capacity': optional, for more complex models
    
    def add_road(self, u, v, a, b):
        """
        Adds a road (edge) from node u to node v.
        Latency function: L(x) = a * x + b
        """
        self.graph.add_edge(u, v, a=a, b=b, flow=0, latency=b)

    def remove_road(self, u, v):
        """Removes a road between u and v if it exists."""
        if self.graph.has_edge(u, v):
            self.graph.remove_edge(u, v)

    def update_edge_latencies(self):
        """
        Updates the 'weight' attribute of each edge based on its current flow.
        This 'weight' is used by Dijkstra's algorithm.
        """
        for u, v, data in self.graph.edges(data=True):
            flow = data['flow']
            a = data['a']
            b = data['b']
            lat = a * flow + b
            data['latency'] = lat 
            # networkx uses 'weight' for shortest path by default
            data['weight'] = lat 

    def reset_flows(self):
        """Resets all edge flows to 0."""
        for u, v in self.graph.edges:
            self.graph[u][v]['flow'] = 0

    def get_path_cost(self, path):
        """Calculates total latency for a given path under current web state."""
        cost = 0.0
        for i in range(len(path) - 1):
            u, v = path[i], path[i+1]
            cost += self.graph[u][v]['latency']
        return cost
        
    def get_latency(self, u, v, flow):
        """Calculates latency for a specific edge given a hypothetical flow."""
        data = self.graph[u][v]
        return data['a'] * flow + data['b']
