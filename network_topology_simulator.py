import random
import time
import json
from datetime import datetime
from typing import Dict, List, Tuple, Any
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict, deque
import threading

class NetworkNode:
    """Represents a network node (router, switch, optical device)"""
    
    def __init__(self, node_id: str, node_type: str, location: tuple = None):
        self.node_id = node_id
        self.node_type = node_type  # 'optical', 'microwave', 'router', 'switch'
        self.location = location or (random.uniform(0, 100), random.uniform(0, 100))
        self.interfaces = {}
        self.status = 'active'
        self.load = 0.0  # Current traffic load percentage
        self.packet_buffer = deque(maxlen=1000)
        self.stats = {
            'packets_sent': 0,
            'packets_received': 0,
            'packets_dropped': 0,
            'bytes_processed': 0
        }
        
    def add_interface(self, interface_name: str, bandwidth_gbps: float = 10.0):
        """Add network interface to node"""
        self.interfaces[interface_name] = {
            'bandwidth_gbps': bandwidth_gbps,
            'status': 'up',
            'utilization': 0.0,
            'connected_to': None
        }
    
    def process_packet(self, packet: dict) -> bool:
        """Process incoming packet"""
        if self.status != 'active':
            self.stats['packets_dropped'] += 1
            return False
            
        if len(self.packet_buffer) >= self.packet_buffer.maxlen:
            self.stats['packets_dropped'] += 1
            return False
            
        self.packet_buffer.append(packet)
        self.stats['packets_received'] += 1
        self.stats['bytes_processed'] += packet.get('size', 1500)
        return True
    
    def send_packet(self, packet: dict):
        """Send packet from node"""
        self.stats['packets_sent'] += 1
        self.stats['bytes_processed'] += packet.get('size', 1500)

class NetworkLink:
    """Represents a link between two network nodes"""
    
    def __init__(self, node1: str, node2: str, link_type: str = 'fiber', 
                 bandwidth_gbps: float = 10.0, latency_ms: float = 1.0):
        self.node1 = node1
        self.node2 = node2
        self.link_type = link_type  # 'fiber', 'microwave', 'copper'
        self.bandwidth_gbps = bandwidth_gbps
        self.latency_ms = latency_ms
        self.status = 'up'
        self.utilization = 0.0
        self.packet_loss_rate = 0.001  # 0.1% default packet loss
        
    def calculate_distance(self, nodes: Dict[str, NetworkNode]) -> float:
        """Calculate physical distance between nodes"""
        if self.node1 in nodes and self.node2 in nodes:
            loc1 = nodes[self.node1].location
            loc2 = nodes[self.node2].location
            return np.sqrt((loc1[0] - loc2[0])**2 + (loc1[1] - loc2[1])**2)
        return 0.0

class NetworkTopologySimulator:
    """Network topology simulator for testing deployment scenarios"""
    
    def __init__(self):
        self.nodes = {}
        self.links = []
        self.traffic_flows = []
        self.simulation_stats = {
            'total_packets': 0,
            'dropped_packets': 0,
            'average_latency': 0.0,
            'network_utilization': 0.0
        }
        self.running = False
    
    def add_node(self, node_id: str, node_type: str, location: tuple = None):
        """Add node to network topology"""
        node = NetworkNode(node_id, node_type, location)
        
        # Add default interfaces based on node type
        if node_type == 'optical':
            node.add_interface('eth0', 100.0)  # 100G optical
            node.add_interface('eth1', 100.0)
            node.add_interface('client0', 10.0)  # 10G client
            node.add_interface('client1', 10.0)
        elif node_type == 'microwave':
            node.add_interface('rf0', 1.0)  # 1G microwave
            node.add_interface('rf1', 1.0)
            node.add_interface('mgmt', 0.1)  # 100M management
        elif node_type == 'router':
            for i in range(8):  # 8 port router
                node.add_interface(f'ge-0/0/{i}', 1.0)
        elif node_type == 'switch':
            for i in range(24):  # 24 port switch
                node.add_interface(f'eth{i}', 1.0)
        
        self.nodes[node_id] = node
        return node
    
    def add_link(self, node1: str, node2: str, link_type: str = 'fiber',
                 bandwidth_gbps: float = 10.0, latency_ms: float = 1.0):
        """Add link between two nodes"""
        if node1 in self.nodes and node2 in self.nodes:
            link = NetworkLink(node1, node2, link_type, bandwidth_gbps, latency_ms)
            
            # Adjust latency based on distance for realism
            distance = link.calculate_distance(self.nodes)
            if link_type == 'fiber':
                # Fiber: ~5μs per km, plus equipment delays
                link.latency_ms = max(1.0, (distance * 0.005) + random.uniform(0.5, 2.0))
            elif link_type == 'microwave':
                # Microwave: ~3.3μs per km, plus processing delays
                link.latency_ms = max(2.0, (distance * 0.0033) + random.uniform(1.0, 5.0))
            
            self.links.append(link)
            return link
        return None
    
    def create_sample_optical_network(self):
        """Create a sample optical network topology"""
        # Add optical nodes
        locations = [
            (10, 50), (30, 70), (50, 60), (70, 40), (90, 50),  # Main ring
            (25, 30), (65, 20), (45, 80)  # Access nodes
        ]
        
        # Core optical nodes (ring topology)
        core_nodes = []
        for i in range(5):
            node_id = f'OPT-CORE-{i+1}'
            node = self.add_node(node_id, 'optical', locations[i])
            core_nodes.append(node_id)
        
        # Create ring connections
        for i in range(len(core_nodes)):
            next_node = (i + 1) % len(core_nodes)
            self.add_link(core_nodes[i], core_nodes[next_node], 'fiber', 100.0, 2.0)
        
        # Add access nodes
        access_nodes = []
        for i in range(3):
            node_id = f'OPT-ACCESS-{i+1}'
            node = self.add_node(node_id, 'optical', locations[5+i])
            access_nodes.append(node_id)
            # Connect to nearest core node
            core_idx = i % len(core_nodes)
            self.add_link(node_id, core_nodes[core_idx], 'fiber', 10.0, 1.5)
        
        # Add microwave backup links
        self.add_link('OPT-CORE-1', 'OPT-CORE-3', 'microwave', 1.0, 10.0)
        self.add_link('OPT-CORE-2', 'OPT-CORE-4', 'microwave', 1.0, 8.0)
        
        print(f"Created optical network with {len(self.nodes)} nodes and {len(self.links)} links")
    
    def add_traffic_flow(self, source: str, destination: str, 
                        bandwidth_mbps: float = 100.0, packet_size: int = 1500):
        """Add traffic flow between nodes"""
        if source in self.nodes and destination in self.nodes:
            flow = {
                'id': f'flow_{len(self.traffic_flows)}',
                'source': source,
                'destination': destination,
                'bandwidth_mbps': bandwidth_mbps,
                'packet_size': packet_size,
                'packets_sent': 0,
                'packets_received': 0,
                'total_latency': 0.0,
                'active': True
            }
            self.traffic_flows.append(flow)
            return flow
        return None
    
    def find_path(self, source: str, destination: str) -> List[str]:
        """Find path between source and destination using Dijkstra's algorithm"""
        if source not in self.nodes or destination not in self.nodes:
            return []
        
        # Build adjacency list
        graph = defaultdict(list)
        for link in self.links:
            if link.status == 'up':
                graph[link.node1].append((link.node2, link.latency_ms))
                graph[link.node2].append((link.node1, link.latency_ms))
        
        # Dijkstra's algorithm
        distances = {node: float('inf') for node in self.nodes}
        distances[source] = 0
        previous = {}
        unvisited = set(self.nodes.keys())
        
        while unvisited:
            current = min(unvisited, key=lambda x: distances[x])
            unvisited.remove(current)
            
            if current == destination:
                break
            
            for neighbor, weight in graph[current]:
                if neighbor in unvisited:
                    new_distance = distances[current] + weight
                    if new_distance < distances[neighbor]:
                        distances[neighbor] = new_distance
                        previous[neighbor] = current
        
        # Reconstruct path
        if destination not in previous and source != destination:
            return []
        
        path = []
        current = destination
        while current is not None:
            path.append(current)
            current = previous.get(current)
        
        return path[::-1]  # Reverse to get source -> destination
    
    def simulate_packet_transmission(self, flow: dict):
        """Simulate packet transmission for a traffic flow"""
        path = self.find_path(flow['source'], flow['destination'])
        if not path or len(path) < 2:
            return False
        
        # Create packet
        packet = {
            'flow_id': flow['id'],
            'source': flow['source'],
            'destination': flow['destination'],
            'size': flow['packet_size'],
            'timestamp': time.time(),
            'path': path.copy()
        }
        
        # Calculate total latency for path
        total_latency = 0.0
        for i in range(len(path) - 1):
            node1, node2 = path[i], path[i + 1]
            link = self.find_link(node1, node2)
            if link and link.status == 'up':
                total_latency += link.latency_ms
                # Add random jitter
                total_latency += random.uniform(0.1, 0.5)
                
                # Simulate packet loss
                if random.random() < link.packet_loss_rate:
                    return False
        
        # Process packet at each node
        for node_id in path:
            node = self.nodes[node_id]
            if not node.process_packet(packet):
                return False
        
        # Update flow statistics
        flow['packets_sent'] += 1
        flow['packets_received'] += 1
        flow['total_latency'] += total_latency
        
        return True
    
    def find_link(self, node1: str, node2: str) -> NetworkLink:
        """Find link between two nodes"""
        for link in self.links:
            if (link.node1 == node1 and link.node2 == node2) or \
               (link.node1 == node2 and link.node2 == node1):
                return link
        return None
    
    def run_simulation(self, duration_seconds: int = 30, packets_per_second: int = 100):
        """Run network simulation"""
        print(f"Starting network simulation for {duration_seconds} seconds...")
        self.running = True
        start_time = time.time()
        
        while self.running and (time.time() - start_time) < duration_seconds:
            # Generate traffic for each active flow
            for flow in self.traffic_flows:
                if flow['active']:
                    # Send packets based on bandwidth
                    packets_to_send = int(flow['bandwidth_mbps'] / 8 / flow['packet_size'] / packets_per_second)
                    packets_to_send = max(1, packets_to_send)  # At least 1 packet
                    
                    for _ in range(packets_to_send):
                        self.simulate_packet_transmission(flow)
                        self.simulation_stats['total_packets'] += 1
            
            time.sleep(1.0 / packets_per_second)  # Control simulation speed
        
        self.running = False
        self.calculate_simulation_stats()
        print("Simulation completed")
    
    def calculate_simulation_stats(self):
        """Calculate overall simulation statistics"""
        total_dropped = sum(node.stats['packets_dropped'] for node in self.nodes.values())
        total_latency = sum(flow['total_latency'] for flow in self.traffic_flows)
        total_received = sum(flow['packets_received'] for flow in self.traffic_flows)
        
        self.simulation_stats = {
            'total_packets': self.simulation_stats['total_packets'],
            'dropped_packets': total_dropped,
            'packet_loss_rate': (total_dropped / max(1, self.simulation_stats['total_packets'])) * 100,
            'average_latency': total_latency / max(1, total_received),
            'throughput_mbps': sum(flow['bandwidth_mbps'] for flow in self.traffic_flows if flow['active'])
        }
    
    def inject_network_failure(self, target_type: str = 'link', target_id: str = None):
        """Inject network failure for testing resilience"""
        if target_type == 'link' and self.links:
            link = random.choice(self.links) if not target_id else self.find_link_by_id(target_id)
            if link:
                link.status = 'down'
                print(f"Injected link failure: {link.node1} <-> {link.node2}")
                return f"Link {link.node1}-{link.node2} failed"
        
        elif target_type == 'node' and self.nodes:
            node_id = random.choice(list(self.nodes.keys())) if not target_id else target_id
            if node_id in self.nodes:
                self.nodes[node_id].status = 'failed'
                print(f"Injected node failure: {node_id}")
                return f"Node {node_id} failed"
        
        return "No failure injected"
    
    def plot_network_topology(self):
        """Visualize network topology"""
        plt.figure(figsize=(12, 8))
        
        # Plot nodes
        for node_id, node in self.nodes.items():
            x, y = node.location
            color = 'red' if node.status == 'failed' else 'lightblue' if node.node_type == 'optical' else 'lightgreen'
            plt.scatter(x, y, c=color, s=200, alpha=0.7)
            plt.annotate(node_id, (x, y), xytext=(5, 5), textcoords='offset points', fontsize=8)
        
        # Plot links
        for link in self.links:
            if link.node1 in self.nodes and link.node2 in self.nodes:
                x1, y1 = self.nodes[link.node1].location
                x2, y2 = self.nodes[link.node2].location
                
                color = 'red' if link.status == 'down' else 'blue' if link.link_type == 'fiber' else 'orange'
                style = '--' if link.link_type == 'microwave' else '-'
                plt.plot([x1, x2], [y1, y2], color=color, linestyle=style, alpha=0.6)
        
        plt.title('Network Topology')
        plt.xlabel('X Coordinate')
        plt.ylabel('Y Coordinate')
        plt.grid(True, alpha=0.3)
        
        # Legend
        import matplotlib.patches as mpatches
        optical_patch = mpatches.Patch(color='lightblue', label='Optical Node')
        other_patch = mpatches.Patch(color='lightgreen', label='Other Node')
        failed_patch = mpatches.Patch(color='red', label='Failed Node')
        fiber_patch = mpatches.Patch(color='blue', label='Fiber Link')
        microwave_patch = mpatches.Patch(color='orange', label='Microwave Link')
        plt.legend(handles=[optical_patch, other_patch, failed_patch, fiber_patch, microwave_patch])
        
        plt.tight_layout()
        plt.show()
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        report = {
            'network_topology': {
                'total_nodes': len(self.nodes),
                'node_types': {node.node_type: sum(1 for n in self.nodes.values() if n.node_type == node.node_type) 
                              for node in self.nodes.values()},
                'total_links': len(self.links),
                'link_types': {}
            },
            'simulation_results': self.simulation_stats,
            'traffic_flows': len(self.traffic_flows),
            'node_statistics': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Node statistics
        for node_id, node in self.nodes.items():
            report['node_statistics'][node_id] = {
                'type': node.node_type,
                'status': node.status,
                'packets_processed': node.stats['packets_received'],
                'packets_sent': node.stats['packets_sent'],
                'packets_dropped': node.stats['packets_dropped'],
                'bytes_processed': node.stats['bytes_processed']
            }
        
        # Link type statistics
        link_types = defaultdict(int)
        for link in self.links:
            link_types[link.link_type] += 1
        report['network_topology']['link_types'] = dict(link_types)
        
        return report

def demonstrate_network_simulation():
    """Demonstrate network topology simulation"""
    print("=== Network Topology Simulator & Analyzer Demo ===\n")
    
    # Create simulator
    simulator = NetworkTopologySimulator()
    
    # Create sample optical network
    simulator.create_sample_optical_network()
    
    # Add traffic flows
    flows = [
        ('OPT-CORE-1', 'OPT-CORE-3', 500.0),  # High bandwidth core traffic
        ('OPT-ACCESS-1', 'OPT-ACCESS-2', 100.0),  # Access traffic
        ('OPT-CORE-2', 'OPT-ACCESS-3', 200.0),  # Core to access
    ]
    
    for source, dest, bandwidth in flows:
        simulator.add_traffic_flow(source, dest, bandwidth)
        print(f"Added traffic flow: {source} -> {dest} ({bandwidth} Mbps)")
    
    # Plot initial topology
    simulator.plot_network_topology()
    
    # Run simulation
    print("\nRunning network simulation...")
    simulation_thread = threading.Thread(
        target=simulator.run_simulation, 
        args=(10, 50)  # 10 seconds, 50 packets/sec
    )
    simulation_thread.start()
    
    # Inject failure during simulation
    time.sleep(3)
    failure_msg = simulator.inject_network_failure('link')
    print(f"Failure injected: {failure_msg}")
    
    simulation_thread.join()
    
    # Generate and display results
    report = simulator.generate_test_report()
    
    print("\n=== SIMULATION RESULTS ===")
    print(f"Total Packets: {report['simulation_results']['total_packets']}")
    print(f"Dropped Packets: {report['simulation_results']['dropped_packets']}")
    print(f"Packet Loss Rate: {report['simulation_results']['packet_loss_rate']:.2f}%")
    print(f"Average Latency: {report['simulation_results']['average_latency']:.2f} ms")
    print(f"Total Throughput: {report['simulation_results']['throughput_mbps']} Mbps")
    
    print(f"\nNetwork Topology: {report['network_topology']['total_nodes']} nodes, {report['network_topology']['total_links']} links")
    
    # Show final topology with failures
    simulator.plot_network_topology()
    
    # Save report
    with open('network_simulation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    print("\nDetailed report saved to: network_simulation_report.json")

if __name__ == "__main__":
    demonstrate_network_simulation()