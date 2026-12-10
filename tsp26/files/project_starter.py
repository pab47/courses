"""
Project starter: plan a delivery tour through Manhattan under three scenarios.

  Scenario 1  every road has the same speed             (so the best tour = shortest distance)
  Scenario 2  avenues are faster than streets           (best tour = shortest time)
  Scenario 3  scenario 2 plus a rush-hour slow zone     (Midtown is congested)

Run:   python project_starter.py
Make your own changes below, in the section marked  >>> YOUR WORK <<<
"""
import matplotlib.pyplot as plt
from manhattan_grid import build_graph, node, travel_matrix
from plot_map import plot_tour
from tsp_solver import solve_tsp, tour_cost

# ---- the stops (approximate intersections; the first one is the start/end) -------------
STOPS = {
    "Penn Station":        ("7th", 34),
    "Empire State":        ("5th", 34),
    "Madison Sq Park":     ("5th", 23),
    "Union Sq (south)":    ("Park", 14),
    "Chelsea Market":      ("9th", 15),
    "Port Authority":      ("8th", 42),
    "Times Square":        ("7th", 42),
    "Grand Central":       ("Park", 42),
    "Rockefeller Center":  ("5th", 50),
    "Columbus Circle":     ("8th", 57),
    "Central Park South":  ("5th", 57),
    "United Nations":      ("1st", 44),
}
names = list(STOPS)
stops = [node(*STOPS[n]) for n in names]

# ---- the three scenarios ----------------------------------------------------------------
SLOW_ZONE = dict(streets=(34, 59), avenues=("6th", "Lexington"), factor=3.0)  # rush hour
scenarios = {
    "1: equal speed":       build_graph(avenue_kmh=25, street_kmh=25),
    "2: avenues faster":    build_graph(avenue_kmh=30, street_kmh=15),
    "3: rush hour":         build_graph(avenue_kmh=30, street_kmh=15, slow_zone=SLOW_ZONE),
}

# ---- plan the tour in each scenario -------------------------------------------------------
results = {}
for label, G in scenarios.items():
    D = travel_matrix(G, stops, weight="time_s")
    order, cost = solve_tsp(D, seconds=5)
    results[label] = (G, D, order, cost)
    print(f"Scenario {label:20s} tour time = {cost/60:6.1f} min")
    print("   order:", " -> ".join(names[i] for i in order) + f" -> {names[order[0]]}")

# ---- draw the three tours side by side ------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(18, 8))
for ax, (label, (G, D, order, cost)) in zip(axes, results.items()):
    plot_tour(G, stops, order, ax=ax, title=f"Scenario {label}: {cost/60:.1f} min")
fig.tight_layout()
fig.savefig("tours.png", dpi=130)
print("saved tours.png")
plt.show()

# ===================================== >>> YOUR WORK <<< =====================================
# 1. Compare the three tours. Do the visiting orders differ? By how much do the times differ?
# 2. "Cost of ignoring reality": plan with scenario 2 (off-peak), then DRIVE that order in
#    scenario 3. Use tour_cost(order_from_2, D_from_3) and compare with the tour planned
#    for scenario 3.
# 3. Pick ONE flavor from the project page and extend this script.
# =============================================================================================
