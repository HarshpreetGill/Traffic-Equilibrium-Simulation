import random
from tqdm import tqdm # optional, for progress
from metrics import calculate_average_travel_time

class TrafficSimulation:
    def __init__(self, network, num_agents, origin_node, target_node):
        self.network = network
        self.agents = []
        self.history = {
            'average_travel_time': [],
            'edge_flows': []
        }
        
        # Initialize agents
        for i in range(num_agents):
            self.agents.append(driver_agent_factory(i, origin_node, target_node))

    def run(self, max_iterations=100, update_rate=0.1, mode='perfect', noise_std=0.0):
        """
        max_iterations: max steps to run
        update_rate: fraction of agents that reconsider their route each step (epsilon-greedy / best response)
        """
        
        # Initial assignment: All agents calculate path on empty network (or random?)
        # Let's start with everyone on empty network shortest path.
        self.network.reset_flows()
        self.network.update_edge_latencies()
        
        print("Initializing agents...")
        for agent in self.agents:
            # Initially, everyone picks best path on empty/current network
            path = agent.evaluate_route(self.network, mode='perfect') # Start rational
            agent.update_path(path)
        
        # Main Loop
        for t in range(max_iterations):
            # 1. Update Network Flows based on current agent paths
            self.network.reset_flows()
            edge_counts = {}
            for agent in self.agents:
                path = agent.current_path
                for i in range(len(path) - 1):
                    u, v = path[i], path[i+1]
                    self.network.graph[u][v]['flow'] += 1
                    
            # 2. Update Network Latencies
            self.network.update_edge_latencies()
            
            # Record Metrics
            avg_time = calculate_average_travel_time(self.agents, self.network)
            self.history['average_travel_time'].append(avg_time)
            
            # Snapshost edge flows
            current_flows = { (u,v): d['flow'] for u,v,d in self.network.graph.edges(data=True) }
            self.history['edge_flows'].append(current_flows)
            
            # Check convergence (change in flows is small?)
            # Heuristic: if avg time stabilizes? 
            # Or if fraction of agents switching is low? 
            
            if t > 5:
                # Simple check: if change in avg travel time is very small
                delta = abs(self.history['average_travel_time'][-1] - self.history['average_travel_time'][-2])
                if delta < 0.01:
                    print(f"Converged at iteration {t}")
                    break

            # Prepare delayed info if needed
            delayed_weights = {}
            if mode == 'delayed':
                # Use latencies from the START of this step (before current flow update?)
                # Or from previous step?
                # Let's say agents act based on latencies observed at t-1.
                # In this loop:
                # 1. We reset flows based on current paths (decided at t-1 or t).
                # 2. We update latencies. -> THIS IS CURRENT t latency.
                # So we should store the latencies from the previous iteration.
                pass 

            # Snapshot current latencies for NEXT step's delayed info
            current_latencies = { (u,v): d['latency'] for u,v,d in self.network.graph.edges(data=True) }

            # 3. Agent Updates (Best Response Dynamics)
            # Only a subset updates to prevent oscillation
            num_updates = int(len(self.agents) * update_rate)
            agents_to_update = random.sample(self.agents, num_updates)
            
            changes = 0
            for agent in agents_to_update:
                old_path = agent.current_path
                
                # For delayed mode, we pass the PREVIOUS step's latencies.
                # In the first step, previous might be empty/initial.
                # Use a stored self.previous_latencies
                
                kwargs = {}
                if mode == 'delayed':
                    if hasattr(self, 'previous_latencies'):
                         kwargs['delayed_weights'] = self.previous_latencies
                    else:
                         # Fallback to current if no history (first step)
                         kwargs['delayed_weights'] = current_latencies

                new_path = agent.evaluate_route(self.network, mode=mode, noise_std=noise_std, **kwargs)
                
                if new_path != old_path:
                    # Check if new path is actually better under CURRENT conditions?
                    # The Evaluate Route ALREADY checks current conditions.
                    # Best Response means we switch if strictly better.
                    current_cost = self.network.get_path_cost(old_path)
                    
                    # NOTE: If we are determining the "move", we usually compare based on PERCEIVED cost.
                    # But for "Best Response" in GT, we often assume we switch if it HELPS.
                    # However, if perception is flawed (delayed/noisy), the agent MIGHT switch to a WORSE path.
                    # So we should compare using the PERCEIVED cost.
                    
                    if mode == 'perfect':
                         new_cost = self.network.get_path_cost(new_path)
                         if new_cost < current_cost:
                            agent.update_path(new_path)
                            changes += 1
                    else:
                         # In noisy/delayed, agents just switch to what they THINK is best.
                         # They might make mistakes.
                         agent.update_path(new_path)
                         changes += 1

            self.previous_latencies = current_latencies
            
            print(f"Iter {t}: Avg Time = {avg_time:.2f}, Swapped = {changes}")

    def get_results(self):
        return self.history

# Helper to avoid circular imports if TrafficSimulation is imported in agent (not the case here)
from .agent import DriverAgent

def driver_agent_factory(i, o, d):
    return DriverAgent(i, o, d)
