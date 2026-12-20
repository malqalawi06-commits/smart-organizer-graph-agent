import os
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from graph_database import get_all_nodes, get_all_edges


def generate_graph_image(output_path="static/graph.png"):
    nodes = get_all_nodes()
    edges = get_all_edges()

    G = nx.DiGraph()

    for node in nodes:
        G.add_node(
            node["id"],
            label=node["label"],
            type=node["type"]
        )

    for edge in edges:
        G.add_edge(
            edge["source"],
            edge["target"],
            relationship=edge["relationship"]
        )

    pos = nx.spring_layout(G, seed=42, k=2.5)

    person_nodes = [n for n in G.nodes if G.nodes[n]["type"] == "Person"]
    task_nodes = [n for n in G.nodes if G.nodes[n]["type"] == "Task"]
    event_nodes = [n for n in G.nodes if G.nodes[n]["type"] == "Event"]
    project_nodes = [n for n in G.nodes if G.nodes[n]["type"] == "Project"]

    plt.figure(figsize=(10, 8))

    if person_nodes:
        nx.draw_networkx_nodes(G, pos, nodelist=person_nodes, node_shape="o", node_size=3000, node_color="#93c5fd", label="Person")
    if task_nodes:
        nx.draw_networkx_nodes(G, pos, nodelist=task_nodes, node_shape="s", node_size=3000, node_color="#fde047", label="Task")
    if event_nodes:
        nx.draw_networkx_nodes(G, pos, nodelist=event_nodes, node_shape="D", node_size=3000, node_color="#f87171", label="Event")
    if project_nodes:
        nx.draw_networkx_nodes(G, pos, nodelist=project_nodes, node_shape="h", node_size=3500, node_color="#c084fc", label="Project")

    if G.edges:
        nx.draw_networkx_edges(
            G, pos, arrows=True, arrowstyle="-|>", arrowsize=20, width=2, connectionstyle="arc3,rad=0.05"
        )

    labels = {n: G.nodes[n]["label"] for n in G.nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, font_weight="bold")

    edge_labels = {(source, target): data["relationship"] for source, target, data in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, rotate=False)

    plt.title("Student Smart Organizer - Graph Database", fontsize=14)
    plt.legend(scatterpoints=1)
    plt.axis("off")
    plt.tight_layout()

    # Ensure output directory exists
    dir_name = os.path.dirname(output_path)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)

    plt.savefig(output_path, bbox_inches="tight", dpi=150)
    plt.close()
    return output_path


if __name__ == "__main__":
    generate_graph_image("static/graph.png")
    print("Graph image saved to static/graph.png")