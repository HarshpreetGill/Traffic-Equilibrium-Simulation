def calculate_average_travel_time(agents, network):
    """
    Computes the average travel time of all agents in the system.
    """
    total_time = 0.0
    for agent in agents:
        # Calculate time based on CURRENT network state (latencies)
        cost = network.get_path_cost(agent.current_path)
        total_time += cost
    
    if not agents:
        return 0.0
        
    return total_time / len(agents)
