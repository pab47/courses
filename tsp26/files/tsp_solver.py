"""
Small helper that wraps the OR-Tools TSP steps you saw in tsp_example.py.

    from tsp_solver import solve_tsp, tour_cost
    order, cost = solve_tsp(D)          # D = square list-of-lists of INTEGERS, stop 0 = start
    cost2 = tour_cost(order, D2)        # cost of the SAME order under a different matrix D2

`order` lists the stop numbers in visiting order, starting with 0. The tour returns to 0.
Works for symmetric AND asymmetric matrices.
"""
from ortools.constraint_solver import pywrapcp, routing_enums_pb2


def solve_tsp(D, seconds=2):
    n = len(D)
    manager = pywrapcp.RoutingIndexManager(n, 1, 0)          # n stops, 1 vehicle, start = 0
    routing = pywrapcp.RoutingModel(manager)

    def cost(from_index, to_index):
        return int(D[manager.IndexToNode(from_index)][manager.IndexToNode(to_index)])

    routing.SetArcCostEvaluatorOfAllVehicles(routing.RegisterTransitCallback(cost))
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.seconds = seconds                      # let the search improve the tour
    solution = routing.SolveWithParameters(params)
    if solution is None:
        raise RuntimeError("No solution found")
    order, index = [], routing.Start(0)
    while not routing.IsEnd(index):
        order.append(manager.IndexToNode(index))
        index = solution.Value(routing.NextVar(index))
    return order, solution.ObjectiveValue()


def tour_cost(order, D):
    """Total cost of visiting `order` and returning to the first stop, using matrix D."""
    return sum(D[order[k]][order[(k + 1) % len(order)]] for k in range(len(order)))
