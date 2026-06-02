import matplotlib.pyplot as plt
import networkx as nx
from traffic_sim.network import TrafficNetwork
from traffic_sim.simulation import TrafficSimulation

def setup_braess_network(add_extra_road=False):
    net = TrafficNetwork()
    
    # Nodes: 'S', 'A', 'B', 'T'
    # Edges:
    # S->A: L(x) = x/100
    # S->B: L(x) = 45
    # A->T: L(x) = 45
    # B->T: L(x) = x/100
    
    # Note: 'a' is coefficient for x, 'b' is constant
    net.add_road('S', 'A', a=0.01, b=0)
    net.add_road('S', 'B', a=0, b=45)
    net.add_road('A', 'T', a=0, b=45)
    net.add_road('B', 'T', a=0.01, b=0)
    
    if add_extra_road:
        # A->B: L(x) = 0
        net.add_road('A', 'B', a=0, b=0)
        
    return net

def plot_results(hist_A, hist_B):
    plt.figure(figsize=(10, 6))
    
    # Plot Average Travel Time Convergence
    plt.plot(hist_A['average_travel_time'], label='Scenario A (No Link)', linewidth=2)
    plt.plot(hist_B['average_travel_time'], label='Scenario B (With Link)', linewidth=2, linestyle='--')
    
    plt.title('Braess Paradox - Average Travel Time')
    plt.xlabel('Iteration')
    plt.ylabel('Avg Travel Time (cost)')
    plt.legend()
    plt.grid(True)
    
    plt.savefig('braess_result.png')
    print("Plot saved to braess_result.png")

def main():
    NUM_AGENTS = 4000
    ITERATIONS = 50
    
    print(f"--- Running Scenario A: Base Network ({NUM_AGENTS} agents) ---")
    net_A = setup_braess_network(add_extra_road=False)
    sim_A = TrafficSimulation(net_A, NUM_AGENTS, 'S', 'T')
    sim_A.run(max_iterations=ITERATIONS, update_rate=0.05) # Lower update rate for stability
    res_A = sim_A.get_results()
    final_time_A = res_A['average_travel_time'][-1]
    print(f"Final Avg Time (Scenario A): {final_time_A:.2f}")

    print(f"\n--- Running Scenario B: With Extra Link A->B ({NUM_AGENTS} agents) ---")
    net_B = setup_braess_network(add_extra_road=True)
    sim_B = TrafficSimulation(net_B, NUM_AGENTS, 'S', 'T')
    sim_B.run(max_iterations=ITERATIONS, update_rate=0.05)
    res_B = sim_B.get_results()
    final_time_B = res_B['average_travel_time'][-1]
    print(f"Final Avg Time (Scenario B): {final_time_B:.2f}")

    # Detection logic
    print("\n--- RESULTS ---")
    print(f"Time w/o link: {final_time_A:.2f}")
    print(f"Time w/ link:  {final_time_B:.2f}")
    
    if final_time_B > final_time_A:
        print(">>> BRAESS PARADOX DETECTED! <<<")
        print("Adding the 'better' road made everyone worse off.")
    else:
        print("Paradox not observed (or not converged).")

    plot_results(res_A, res_B)

if __name__ == "__main__":
    main()
