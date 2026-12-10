"""
Drawing helpers for the stylized Manhattan map.

  plot_network(G)            draws the roads:
                               avenues in BLUE shades, streets in ORANGE/RED shades
                               one-way roads have an arrow (darker color families below)
                               two-way roads are plain, thicker lines
  plot_tour(G, stops, order) draws a tour on top of the map

Colors
    one-way avenue   blue          (arrow shows the direction)
    two-way avenue   purple
    one-way street   orange        (arrow shows the direction)
    two-way street   red
"""
import matplotlib.pyplot as plt
import networkx as nx

COLORS = {
    ("avenue", True): "#1f77b4",    # one-way avenue
    ("avenue", False): "#7b2d9b",   # two-way avenue
    ("street", True): "#ff9f1c",    # one-way street
    ("street", False): "#d62828",   # two-way street
}
LABELS = {
    ("avenue", True): "one-way avenue",
    ("avenue", False): "two-way avenue",
    ("street", True): "one-way street",
    ("street", False): "two-way street",
}


def _xy(G, n):
    return G.nodes[n]["lon"], G.nodes[n]["lat"]


def plot_network(G, ax=None, arrows=True, label_nodes=False, title=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 9))
    drawn = set()
    for u, v, d in G.edges(data=True):
        key = (d["kind"], d["oneway"])
        (x1, y1), (x2, y2) = _xy(G, u), _xy(G, v)
        if d["oneway"]:
            ax.plot([x1, x2], [y1, y2], color=COLORS[key], lw=1.0, zorder=1)
            if arrows:
                ax.annotate("", xy=(x1 + 0.62 * (x2 - x1), y1 + 0.62 * (y2 - y1)),
                            xytext=(x1 + 0.38 * (x2 - x1), y1 + 0.38 * (y2 - y1)),
                            arrowprops=dict(arrowstyle="-|>", color=COLORS[key],
                                            lw=0, mutation_scale=11), zorder=2)
        elif (v, u) not in drawn:
            ax.plot([x1, x2], [y1, y2], color=COLORS[key], lw=2.2, zorder=1)
            drawn.add((u, v))
    if label_nodes:
        for n in G.nodes:
            x, y = _xy(G, n)
            ax.text(x, y, f"{G.nodes[n]['avenue']}\n{G.nodes[n]['street']}", fontsize=5,
                    ha="center", va="center", zorder=5)
    for key in COLORS:
        if any((d["kind"], d["oneway"]) == key for _, _, d in G.edges(data=True)):
            ax.plot([], [], color=COLORS[key], lw=2.2 if not key[1] else 1.2, label=LABELS[key])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4, fontsize=7, frameon=False)
    ax.set_aspect(1 / 0.758)            # lat/lon scale at New York's latitude
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10)
    return ax


def plot_tour(G, stops, order, ax=None, weight="time_s", color="black", title=None,
              show_map=True):
    """order = list of indices into `stops` (starting stop first). Tour returns to start."""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 9))
    if show_map:
        plot_network(G, ax=ax, arrows=True)
    n = len(order)
    for k in range(n):
        a, b = stops[order[k]], stops[order[(k + 1) % n]]
        path = nx.shortest_path(G, a, b, weight=weight)
        ax.plot([_xy(G, p)[0] for p in path], [_xy(G, p)[1] for p in path],
                color=color, lw=2.6, alpha=0.75, zorder=3)
    for k, i in enumerate(order):
        x, y = _xy(G, stops[i])
        ax.scatter(x, y, s=60, c="white", edgecolors="black", zorder=4)
        ax.text(x, y, str(k), fontsize=7, ha="center", va="center", zorder=5)
    if title:
        ax.set_title(title, fontsize=10)
    return ax
