# Network Topology Simulator & Analyzer

A Python-based simulator for **network topology design, traffic simulation, and performance analysis**.  
This project demonstrates automated analysis of network nodes, links, traffic flows, and resilience testing by injecting failures.

---

##  Features
- **Node Simulation:** Optical devices, microwave links, routers, switches  
- **Topology Design:** Ring, access, and backup links  
- **Traffic Simulation:** Multi-flow packet transmission, latency and throughput measurement  
- **Failure Injection:** Node and link failures to test network resilience  
- **Visualization:** Interactive network topology plots using `matplotlib`  
- **Reporting:** Generates JSON simulation reports with node, link, and traffic statistics  

---

## 📂 Project Structure
```text
network-topology-simulator/
├── network_topology_simulator.py  # Main simulator script
├── network_simulation_report.json # Generated report (after run)
├── README.md                      # Project documentation
└── requirements.txt               # Optional: Python dependencies
