"""
Stylized Manhattan street network as a directed graph (NetworkX DiGraph).

THIS IS NOT REAL MAP DATA. It copies the features that matter for routing:
  * avenues run north-south, streets run east-west
  * one-way avenues, alternating one-way streets, a few two-way crosstown streets
  * a "slow zone" you can use to model rush-hour congestion
Directions of the avenues are approximate and meant for teaching.

Every edge carries:
  kind      "avenue" or "street"
  oneway    True if the road can only be driven in this direction
  length_m  length in meters
  speed_kmh speed used for this edge (after any slowdown)
  time_s    travel time in seconds  (= length / speed)

Typical use
    from manhattan_grid import build_graph, node, travel_matrix
    G = build_graph()                                   # whole map
    stops = [node("5th", 42), node("Park", 57), node("8th", 34)]
    D = travel_matrix(G, stops, weight="time_s")         # integer matrix for OR-Tools
"""
import math
import networkx as nx

# West -> east, with direction of travel: N = uptown, S = downtown, B = both ways.
AVENUES = [
    ("11th", "N"), ("10th", "N"), ("9th", "S"), ("8th", "N"), ("7th", "S"),
    ("6th", "N"), ("5th", "S"), ("Madison", "N"), ("Park", "B"),
    ("Lexington", "S"), ("3rd", "N"), ("2nd", "S"), ("1st", "N"),
]
STREETS = list(range(14, 60))                  # 14th ... 59th Street
TWO_WAY_STREETS = {14, 23, 34, 42, 57, 59}     # wide crosstown streets (two-way)
AVE_SPACING_M = 270.0                          # distance between neighboring avenues
ST_SPACING_M = 80.0                            # distance between neighboring streets
ORIGIN_LAT, ORIGIN_LON = 40.7406, -74.0018     # approx. 14th St & 8th Ave
ROT = math.radians(29.0)                       # Manhattan's grid is ~29 deg off true north


def node(avenue, street):
    """Name of the intersection of an avenue and a street, e.g. node('5th', 42)."""
    return f"{avenue}_{street}"


def _latlon(x, y):
    east = x * math.cos(ROT) + y * math.sin(ROT)
    north = -x * math.sin(ROT) + y * math.cos(ROT)
    return (ORIGIN_LAT + north / 111_320.0,
            ORIGIN_LON + east / (111_320.0 * math.cos(math.radians(ORIGIN_LAT))))


def build_graph(avenue_kmh=30.0, street_kmh=20.0, streets=None, avenues=None,
                slow_zone=None, all_two_way=False):
    """
    avenue_kmh, street_kmh : free-flow speed on avenues / streets (km/h)
    streets  : (first, last) street numbers to include, e.g. (34, 42). Default: all.
    avenues  : list of avenue names to include, e.g. ["6th", "5th", "Madison"]. Default: all.
    slow_zone: dict(streets=(34, 59), avenues=("6th", "Lexington"), factor=2.5)
               edges with BOTH ends inside the zone take `factor` times longer.
    all_two_way: if True, ignore the one-way rules (every road two-way). For comparison.
    """
    ave_all = [a for a, _ in AVENUES]
    ave_dir = dict(AVENUES)
    s_lo, s_hi = streets if streets else (STREETS[0], STREETS[-1])
    s_list = [s for s in STREETS if s_lo <= s <= s_hi]
    a_list = [a for a in ave_all if (avenues is None or a in avenues)]

    def in_zone(a, s):
        if not slow_zone:
            return False
        z0, z1 = slow_zone["streets"]
        a0, a1 = slow_zone["avenues"]
        return z0 <= s <= z1 and ave_all.index(a0) <= ave_all.index(a) <= ave_all.index(a1)

    G = nx.DiGraph()
    for a in a_list:
        for s in s_list:
            x = ave_all.index(a) * AVE_SPACING_M
            y = (s - STREETS[0]) * ST_SPACING_M
            lat, lon = _latlon(x, y)
            G.add_node(node(a, s), avenue=a, street=s, lat=lat, lon=lon)

    def add(u, v, length, speed, kind, oneway):
        (a1, s1), (a2, s2) = ((G.nodes[u]["avenue"], G.nodes[u]["street"]),
                              (G.nodes[v]["avenue"], G.nodes[v]["street"]))
        slow = slow_zone["factor"] if (in_zone(a1, s1) and in_zone(a2, s2)) else 1.0
        eff_speed = speed / slow
        G.add_edge(u, v, kind=kind, oneway=oneway, length_m=length,
                   speed_kmh=eff_speed, time_s=length / (eff_speed / 3.6))

    # avenues: neighboring streets along the same avenue
    for a in a_list:
        d = "B" if all_two_way else ave_dir[a]
        for s_a, s_b in zip(s_list[:-1], s_list[1:]):
            lo, hi = node(a, s_a), node(a, s_b)
            if d in ("N", "B"):
                add(lo, hi, ST_SPACING_M, avenue_kmh, "avenue", d != "B")
            if d in ("S", "B"):
                add(hi, lo, ST_SPACING_M, avenue_kmh, "avenue", d != "B")
    # streets: neighboring avenues along the same street (even = eastbound, odd = westbound)
    for s in s_list:
        two = all_two_way or s in TWO_WAY_STREETS
        for a_w, a_e in zip(a_list[:-1], a_list[1:]):
            w, e = node(a_w, s), node(a_e, s)
            if two or s % 2 == 0:
                add(w, e, AVE_SPACING_M, street_kmh, "street", not two)
            if two or s % 2 == 1:
                add(e, w, AVE_SPACING_M, street_kmh, "street", not two)
    return G


def travel_matrix(G, stops, weight="time_s"):
    """
    Square matrix D (list of lists of INTEGERS) where D[i][j] is the cheapest way to get
    from stops[i] to stops[j] on the directed map G.
    weight = "length_m" (distance in meters) or "time_s" (travel time in seconds).
    Because of one-way roads, D[i][j] is usually not equal to D[j][i].
    """
    D = []
    for u in stops:
        dist = nx.single_source_dijkstra_path_length(G, u, weight=weight)
        D.append([int(round(dist[v])) for v in stops])
    return D


def path_between(G, u, v, weight="time_s"):
    """List of intersections on the cheapest path from u to v."""
    return nx.shortest_path(G, u, v, weight=weight)


if __name__ == "__main__":
    G = build_graph()
    print(G.number_of_nodes(), "intersections,", G.number_of_edges(), "directed road pieces")
    print("every intersection can reach every other:", nx.is_strongly_connected(G))
