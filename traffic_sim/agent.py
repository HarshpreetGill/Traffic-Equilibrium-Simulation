import networkx as nx
import random
import numpy as np

class DriverAgent:
    def __init__(self, agent_id, origin, destination):
        self.id = agent_id
        self.origin = origin
        self.destination = destination
        self.current_path = []
        self.current_travel_time = 0.0

    def evaluate_route(self, network, mode='perfect', noise_std=0.0, **kwargs):
        """
        Decides the best route based on current network state.
        
        mode:
         - 'perfect': exact current latencies
         - 'delayed': uses latencies from previous step
         - 'noisy': adds gaussian noise to edge weights before finding path
        """
        
        if mode == 'perfect':
            # Use the current exact 'weight' on edges
            try:
                path = nx.shortest_path(network.graph, self.origin, self.destination, weight='weight')
                return path
            except nx.NetworkXNoPath:
                return self.current_path # Keep existing if no path found (shouldn't happen in this topo)

        elif mode == 'delayed':
            # Use provided delayed_weights dictionary
            # delayed_weights should be a dict of (u, v) -> weight/latency
            delayed_weights = kwargs.get('delayed_weights', {})
            
            def delayed_weight_func(u, v, d):
                return delayed_weights.get((u, v), d.get('weight', 1.0))
                
            try:
                path = nx.shortest_path(network.graph, self.origin, self.destination, weight=delayed_weight_func)
                return path
            except nx.NetworkXNoPath:
                return self.current_path

        elif mode == 'noisy':
            # Create a temporary view with noisy weights
            # This is expensive if done per agent per step for 4000 agents.
            # Optimization: Pre-calculate noisy graph once per step or just add noise to decision score?
            # For correctness of "perceived" latency, we should ideally distort the graph.
            # To be efficient, we might just apply noise to the 'a' or 'b' coefficient temporarily 
            # or simply assume the agent estimates path costs with error.
            
            # Since Dijkstra is expensive to run 4000 times with DIFFERENT weights, 
            # 'perfect' is the primary mode we need for Wardrop.
            # For 'noisy', we can implement it by just perturbing the result cost? 
            # No, that doesn't change the path choice logic. 
            
            # A valid approach for 'noisy' pathfinding without killing performance:
            # Agents make errors. Maybe they pick the 2nd best path with some probability?
            # Or we add noise to the edge weights.
            # Let's stick effectively to 'perfect' for the main loop, but allow a custom function helper 
            # if we really want strict noisy implementation. 
            
            # For now, let's implement the standard shortest path.
            # If we need noise, we can implement a custom weight function.
            
            def heuristic_weight(u, v, d):
                base = d.get('weight', d.get('latency', 0))
                noise = random.gauss(0, noise_std)
                return max(0.1, base + noise) # Latency can't be negative
            
            try:
                path = nx.shortest_path(network.graph, self.origin, self.destination, weight=heuristic_weight)
                return path
            except Exception:
                return self.current_path

        return self.current_path

    def update_path(self, new_path):
        self.current_path = new_path
