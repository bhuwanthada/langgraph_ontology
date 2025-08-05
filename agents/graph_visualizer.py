from pyvis.network import Network
import matplotlib.pyplot as plt
import networkx as nx
from graphviz import Digraph
from typing import List
from pathlib import Path
import os
import math
import csv
import random
import plotly.graph_objects as go
import hashlib
from collections import defaultdict
import csv


G = nx.DiGraph()


def visualize_risks(risks, output_file="risk_graph.html"):
    net = Network(height="600px", width="100%", notebook=False)
    for idx, risk in enumerate(risks):
        net.add_node(f"R{idx}", label=risk["Risk"], color="red")
        net.add_node(f"C{idx}", label=risk["Consequence"], color="orange")
        net.add_node(f"M{idx}", label=risk["Mitigation"], color="green")
        net.add_edge(f"R{idx}", f"C{idx}")
        net.add_edge(f"R{idx}", f"M{idx}")
    net.show(output_file)
    return output_file


def generate_graph(data):
    for item in data:
        risk_node = f"{item['risk_id']} ({item['Type']})"
        G.add_node(risk_node, label='RiskOpportunity')

        for rel in item["relationships"]:
            relation = rel["relation"]
            label = rel["label"]
            node_data = rel["node"]

            # Create a node identifier for the connected node
            if "name" in node_data:
                connected_node = f"{label}: {node_data['name']}"
            elif "vector" in node_data:
                connected_node = f"{label}: Vector"
            else:
                connected_node = f"{label}: Unknown"

            # Add edge with relation as label
            G.add_node(connected_node, label=label)
            G.add_edge(risk_node, connected_node, label=relation)

    # Draw the graph
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, k=0.8)

    # Draw nodes
    nx.draw_networkx_nodes(G, pos, node_color='skyblue', node_size=2000)
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')

    # Draw edges
    nx.draw_networkx_edges(G, pos, arrowstyle='-|>', arrowsize=20)
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color='red')

    plt.title("RiskOpportunity Graph Visualization", fontsize=14)
    plt.axis('off')
    plt.tight_layout()
    plt.show()


def generate_image_as_langflow_image(data):
    """This method used to generate image as langflow."""

    # Create directed graph
    dot = Digraph(comment="LangFlow-style Risk Graph", format='png')
    dot.attr(rankdir='LR', splines='polyline', fontname='Arial')

    # Add nodes and edges
    for entry in data:
        risk_id = entry["risk_id"]
        label = f'{risk_id}\n({entry["Type"]})'
        dot.node(risk_id, label=label, shape='box', style='filled', color='lightblue')

        for idx, rel in enumerate(entry['relationships']):
            target_node = rel['node'].get('name', f'{rel["label"]} {idx}')
            target_id = f'{risk_id}_{rel["relation"]}_{idx}'

            # Add connected node
            dot.node(target_id, label=target_node, shape='box', style='filled', color='lightgrey')
            dot.edge(risk_id, target_id, label=rel["relation"], fontcolor='red')

        current_path = os.getcwd()
        file_path = os.path.join(current_path, f"chart_{risk_id}.png")


def generate_graph_result(data) -> List[str]:
    result_dir = []
    # Define output path using pathlib and os
    output_dir = Path(os.getcwd()) / "output"
    output_dir.mkdir(exist_ok=True)

    # Create Graphviz directed graph
    dot = Digraph(comment="LangFlow-style Risk Graph")
    dot.attr(rankdir='LR', splines='polyline', fontname='Arial')

    # Add nodes and edges
    for entry in data:
        risk_id = entry["risk_id"]
        risk_label = f'{risk_id}\n({entry["Type"]})'
        dot.node(risk_id, label=risk_label, shape='box', style='filled', color='lightblue')

        for idx, rel in enumerate(entry["relationships"]):
            target_node = rel['node'].get('name', f'{rel["label"]} {idx}')
            target_id = f'{risk_id}_{rel["relation"]}_{idx}'
            dot.node(target_id, label=target_node, shape='box', style='filled', color='lightgrey')
            dot.edge(risk_id, target_id, label=rel["relation"], fontcolor='red')

        # Render the diagram
        # output_file = output_dir / f"{risk_id}.png"
        output_file_path = os.path.join(output_dir, f"{risk_id}.png")
        dot.render(output_file_path, cleanup=True)
        print(f"✅ Diagram saved at: {output_file_path}")
        result_dir.append(output_file_path)
    return result_dir


def generate_image_using_plotly(data):
    nodes = {}
    edges = []
    output = []

    x_spacing = 3.5
    y_spacing = 3.0
    base_y = 2.0

    for i, item in enumerate(data):
        source_id = item["risk_id"]
        source_label = f'{source_id}\n({item["Type"]})'
        source_x = 0
        source_y = base_y - i * y_spacing
        nodes[source_id] = {"id": source_id, "label": source_label, "x": source_x, "y": source_y}

        for j, rel in enumerate(item["relationships"]):
            relation = rel["relation"]
            node_data = rel["node"]
            label = rel["label"]

            target_label = node_data.get("name", label + f"_{j}")
            target_id = f"{source_id}_{relation}_{j}"
            target_x = source_x + x_spacing
            target_y = source_y - j * 0.3
            nodes[target_id] = {"id": target_id, "label": target_label, "x": target_x, "y": target_y}
            edges.append({"source": source_id, "target": target_id, "label": relation})

    fig = go.Figure()

    for node in nodes.values():
        fig.add_trace(go.Scatter(
            x=[node["x"]],
            y=[node["y"]],
            mode="markers+text",
            marker=dict(size=60, color="lightblue", line=dict(width=2, color="blue")),
            text=[node["label"]],
            textposition="bottom center",
            hoverinfo="text"
        ))

    for edge in edges:
        src = nodes[edge["source"]]
        tgt = nodes[edge["target"]]
        fig.add_annotation(
            x=tgt["x"], y=tgt["y"],
            ax=src["x"], ay=src["y"],
            xref="x", yref="y",
            axref="x", ayref="y",
            text=edge["label"],
            showarrow=True,
            arrowhead=3,
            arrowsize=1.5,
            arrowwidth=1,
            arrowcolor="gray",
            font=dict(color="red", size=10)
        )

    fig.update_layout(
        title="LangFlow-style Risk Graph",
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor="white"
    )

    # Save image using Kaleido
    output_dir = Path(os.getcwd()) / "output"
    output_dir.mkdir(exist_ok=True)
    output_path = str(output_dir / f"{str(random.randint(0,100))}.png")
    fig.write_image(str(output_path), format="png", width=1000, height=600)
    # fig.write_image(output_path)
    output.append(output_path)

    # Optional: Show interactive figure in browser
    # fig.show()

    return output


def generate_html_based_plotly_chart(data):
    nodes = []
    edges = []
    node_index = {}
    x_start, y_start = 0, 0
    x_gap = 10
    y_gap = 3

    # Step 2A: Create nodes and links
    for i, entry in enumerate(data):
        risk_id = entry['risk_id']
        risk_type = entry['Type']
        risk_color = 'red' if risk_type == 'Risk' else 'green'
        x, y = x_start + 1, -i * (y_gap - 6)

        node_index[risk_id] = len(nodes)
        nodes.append(dict(id=risk_id, label=f"{risk_id} ({risk_type})", x=x, y=y, color=risk_color))

        for j, rel in enumerate(entry['relationships']):
            name = rel['node'].get('name')
            if not name:
                continue
            target_id = f"{risk_id}_{name}"
            if target_id not in node_index:
                node_index[target_id] = len(nodes)
                nodes.append(dict(id=target_id, label=name, x=x + x_gap,
                                  y=y + (j - len(entry['relationships']) / 2) * 0.8, color='lightblue'))

            edges.append(dict(source=risk_id, target=target_id, label=rel['relation']))

    # Step 2B: Create Scatter plot nodes
    node_x = [n['x'] for n in nodes]
    node_y = [n['y'] for n in nodes]
    node_text = [n['label'] for n in nodes]
    node_color = [n['color'] for n in nodes]

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        textposition="middle center",
        hoverinfo='text',
        marker=dict(color=node_color, size=30, line=dict(width=2, color='black'))
    )

    # Step 2C: Create edge traces
    edge_x, edge_y, edge_labels = [], [], []

    for edge in edges:
        src = nodes[node_index[edge['source']]]
        tgt = nodes[node_index[edge['target']]]
        edge_x += [src['x'], tgt['x'], None]
        edge_y += [src['y'], tgt['y'], None]
        edge_labels.append((src['x'] + tgt['x']) / 2)
        edge_labels.append((src['y'] + tgt['y']) / 2)

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1, color='gray'),
        hoverinfo='none',
        mode='lines',
        text=node_text,
        textposition="middle center",
    )

    # Step 2D: Layout and annotation
    layout = go.Layout(
        title='Interactive Langflow-Style Risk Relationship Diagram',
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=20, r=20, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )

    # Step 2E: Combine and render
    fig = go.Figure(data=[edge_trace, node_trace], layout=layout)
    output_path = os.path.join(os.getcwd(),"output\\langflow_risk_diagram.html")
    fig.write_html(output_path)
    fig.show()
    return output_path


def generate_html_many_to_many_plotly_chart(risk_ids_relations):
    risk_nodes = set()
    rel_nodes = set()
    edges = []
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    for item in risk_ids_relations:
        # rid = item['risk_id']
        # rid = f"{item['risk_id']}:{item['Risk']}"
        rid = f"{item['risk_id']}:{item['project']}"
        risk_nodes.add(rid)
        for rel in item['relationship_path']:
            name = rel.get('target', {}).get('name', '')
            if not name:
                continue
            rel_key = f"{rel['relationship']}::{rel['target']}::{name}"
            rel_nodes.add(rel_key)
            edges.append((rid, rel_key))

    # Assign positions using radial layout
    def radial_layout(center_x, center_y, radius, total, index):
        angle = 2 * math.pi * index / total
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        return x, y

    # Layout positions
    positions = {}
    for i, node in enumerate(sorted(risk_nodes)):
        positions[node] = radial_layout(0, 0, 1.5, len(risk_nodes), i)

    for i, node in enumerate(sorted(rel_nodes)):
        positions[node] = radial_layout(0, 0, 3.5, len(rel_nodes), i)

    # Edge traces
    edge_x = []
    edge_y = []

    for src, dst in edges:
        x0, y0 = positions[src]
        x1, y1 = positions[dst]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=1, color='gray'),
        hoverinfo='none',
        mode='lines'
    )

    # Node traces
    node_x = []
    node_y = []
    node_text = []
    node_color = []

    for node, (x, y) in positions.items():
        node_x.append(x)
        node_y.append(y)
        if node in risk_nodes:
            node_text.append(node)
            node_color.append('skyblue')
        else:
            label = node.split("::")[-1]
            node_text.append(label)
            node_color.append('orange')

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        # textposition="top center",
        textposition="bottom center",
        marker=dict(
            color=node_color,
            size=20,
            line=dict(width=2)
        ),
        hoverinfo='text'
    )

    # Build and save figure
    fig = go.Figure(data=[edge_trace, node_trace],
                    layout=go.Layout(
                        title='Risk-Relationship Mapping',
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=40, l=20, r=20, t=40),
                        xaxis=dict(showgrid=False, zeroline=False),
                        yaxis=dict(showgrid=False, zeroline=False)
                    ))

    # Save to HTML
    output_path = os.path.join(output_dir, "risk_relationship_graph.html")
    fig.write_html(output_path)
    print(f"✅ Interactive graph saved to: {output_path}")
    return output_path


def generate_csv_file(data):
    output_path = os.path.join(os.getcwd(),"output\\risk_relationships.csv")
    csv_filename = output_path
    with open(csv_filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['risk_id', 'Type', 'relation', 'label', 'node_name'])
        for entry in data:
            for rel in entry['relationship_path']:
                name = rel.get('target', {}).get('name', 'N/A')
                writer.writerow([entry['risk_id'], entry['type'], rel['relation'], rel['label'], name])
    return output_path


def generate_csv_two_file(data):
    output_file = os.path.join(os.getcwd(), "output\\risk_relationships_two.csv")

    # Flatten and write to CSV
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        # Write header
        writer.writerow([
            "risk_id",
            "project",
            "type",
            "relationship",
            "target_name",
            "target_label"
        ])

        # Write rows
        for entry in data:
            risk_id = entry.get("risk_id", "")
            project = entry.get("project", "")
            risk_type = entry.get("type", "")
            relationships = entry.get("relationship_path", [])

            for relation in relationships:
                rel_type = relation.get("relationship", "")
                target = relation.get("target", {})
                target_name = target.get("name", "")
                target_label = target.get("label", "")

                writer.writerow([
                    risk_id,
                    project,
                    risk_type,
                    rel_type,
                    target_name,
                    target_label
                ])

    return output_file


def generate_html_chart_with_multi_node_connect(data):
    nodes = {}
    edges = []

    def hash_node(label, value):
        return hashlib.md5(f"{label}:{value}".encode()).hexdigest()

    for item in data:
        for rel in item['relationship_path']:
            src_label = rel['parent_node']
            tgt_label = rel['target_node']
            value = rel['value']
            rel_type = rel['relationship']

            src_id = hash_node(src_label, '')
            tgt_id = hash_node(tgt_label, value)

            if src_id not in nodes:
                nodes[src_id] = {'label': src_label, 'value': '', 'id': src_id}
            if tgt_id not in nodes:
                nodes[tgt_id] = {'label': tgt_label, 'value': value, 'id': tgt_id}

            edges.append({
                'source': src_id,
                'target': tgt_id,
                'relationship': rel_type
            })

    angle_step = 360 / len(nodes)
    positions = {}
    for i, node_id in enumerate(nodes):
        angle = i * angle_step
        x = 300 * (1.5 + 1 * random.uniform(0.8, 1.2)) * (random.choice([-1, 1])) * random.random()
        y = 300 * (1.5 + 1 * random.uniform(0.8, 1.2)) * (random.choice([-1, 1])) * random.random()
        positions[node_id] = (x, y)

    edge_traces = []
    for edge in edges:
        x0, y0 = positions[edge['source']]
        x1, y1 = positions[edge['target']]
        edge_traces.append(go.Scatter(
            x=[x0, x1, None],
            y=[y0, y1, None],
            line=dict(width=1, color='gray'),
            hoverinfo='text',
            mode='lines',
            text=[f"{nodes[edge['source']]['label']} → {nodes[edge['target']]['label']}<br>Rel: {edge['relationship']}"]
        ))

    node_x, node_y, node_text = [], [], []
    for node_id, node in nodes.items():
        x, y = positions[node_id]
        node_x.append(x)
        node_y.append(y)
        label = node['label']
        value = f"<br>{node['value']}" if node['value'] else ''
        node_text.append(f"{label}{value}")

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        textposition="bottom center",
        hoverinfo='text',
        marker=dict(size=30, color='skyblue', line=dict(width=2, color='black'))
    )

    fig = go.Figure(data=edge_traces + [node_trace],
                    layout=go.Layout(
                        title='<b>Risk Relationship Graph</b>',
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20, l=5, r=5, t=40),
                        xaxis=dict(showgrid=False, zeroline=False),
                        yaxis=dict(showgrid=False, zeroline=False)
                    ))
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "risk_relationship_graph.html")
    fig.write_html(output_path)
    print(f"✅ Interactive HTML chart saved as: {output_path}")
    return output_path


def gene_html_one(data):
    # === SETUP ===
    node_positions = {}  # {node_id: (x, y)}
    node_labels = {}  # {node_id: label}
    node_colors = {}  # {node_id: color}
    edges = []  # [{source, target, label}]
    node_levels = {}  # {node_id: level}

    # === CONFIGURE LAYOUT PARAMETERS ===
    x_spacing = 200
    y_spacing = 200

    # === PROCESS NODES AND EDGES ===
    from collections import defaultdict
    import hashlib

    def node_id(label, value):
        return hashlib.md5(f"{label}:{value}".encode()).hexdigest()

    grouped_by_level = defaultdict(list)

    for item in data:
        for rel in item['relationship_path']:
            src_label = rel['parent_node']
            tgt_label = rel['target_node']
            tgt_value = rel['value']
            rel_type = rel['relationship']

            src_id = node_id(src_label, '')  # parent node usually has no value
            tgt_id = node_id(tgt_label, tgt_value)

            # Assign levels (root = 0, then increment)
            src_level = node_levels.get(src_id, 0)
            tgt_level = src_level + 1
            node_levels[src_id] = src_level
            node_levels[tgt_id] = tgt_level

            grouped_by_level[src_level].append(src_id)
            grouped_by_level[tgt_level].append(tgt_id)

            node_labels[src_id] = src_label
            node_labels[tgt_id] = f"{tgt_label}: {tgt_value}"
            edges.append({'source': src_id, 'target': tgt_id, 'label': rel_type})

    # === DEDUPLICATE NODES IN EACH LEVEL ===
    for level in grouped_by_level:
        grouped_by_level[level] = list(dict.fromkeys(grouped_by_level[level]))

    # === ASSIGN POSITIONS ===
    for level in sorted(grouped_by_level.keys()):
        nodes = grouped_by_level[level]
        count = len(nodes)
        x_start = -((count - 1) * x_spacing) / 2
        for i, nid in enumerate(nodes):
            x = x_start + i * x_spacing
            y = -level * y_spacing
            node_positions[nid] = (x, y)

    # === ASSIGN COLORS ===
    for nid, level in node_levels.items():
        if level == 0:
            node_colors[nid] = 'red'
        elif level == 1:
            node_colors[nid] = 'grey'
        elif level == 2:
            node_colors[nid] = 'lightyellow'
        else:
            node_colors[nid] = 'lightgreen'

    # === BUILD EDGES ===
    edge_traces = []
    for edge in edges:
        x0, y0 = node_positions[edge['source']]
        x1, y1 = node_positions[edge['target']]
        edge_traces.append(go.Scatter(
            x=[x0, x1, None],
            y=[y0, y1, None],
            mode='lines',
            line=dict(width=1, color='black'),
            hoverinfo='text',
            text=[edge['label']],
            showlegend=False
        ))

    # === BUILD NODES ===
    node_x, node_y, node_text, node_color = [], [], [], []

    for nid in node_positions:
        x, y = node_positions[nid]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node_labels[nid])
        node_color.append(node_colors[nid])

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        textposition='bottom center',
        marker=dict(size=30, color=node_color, line=dict(width=2, color='black')),
        hoverinfo='text',
        showlegend=False
    )

    # === COMBINE FIGURE ===
    fig = go.Figure(data=edge_traces + [node_trace],
                    layout=go.Layout(
                        title='Risk Relationship Graph',
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20, l=5, r=5, t=40),
                        xaxis=dict(showgrid=False, zeroline=False, visible=False),
                        yaxis=dict(showgrid=False, zeroline=False, visible=False),
                        height=800
                    ))
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "risk_graph.html")
    fig.write_html(output_path)
    print("✅ Interactive chart saved as risk_graph.html")


def generate_csv_file_three(data):
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "risk_relationships.csv")
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['source_label', 'target_label', 'relationship', 'target_value'])
        writer.writeheader()
        for rel in data[0]['relationship_path']:
            writer.writerow({
                'source_label': rel['parent_node'],
                'target_label': rel['target_node'],
                'relationship': rel['relationship'],
                'target_value': rel['value']
            })

    print("✅ CSV saved as: risk_relationships.csv")
    return output_path


# def gene_html_two(data):
#
#
#     # # Sample multiple-root data
#     # data = [
#     #     {
#     #         'id': 'R19',
#     #         'project': 'Adelaide Advanced Water Treatment Facility',
#     #         'label': 'RiskOpportunity',
#     #         'type': 'Risk',
#     #         'relationship_path': [
#     #             {'parent_node': 'RiskOpportunity', 'target_node': 'Category',
#     #              'relationship': 'BELONGS_TO_RISK_CATEGORY', 'value': 'Technical'},
#     #             {'parent_node': 'Category', 'target_node': 'Level1Category', 'relationship': 'LEVEL1_RISK_CATEGORY',
#     #              'value': 'Technical'},
#     #             {'parent_node': 'Level1Category', 'target_node': 'Level2Category',
#     #              'relationship': 'LEVEL2_RISK_CATEGORY', 'value': 'Design and Engineering'},
#     #             {'parent_node': 'Level2Category', 'target_node': 'RBSCategoryDescription',
#     #              'relationship': 'DESCRIBE_NANTURE_OF_RISK', 'value': 'Risk: Design flaws'},
#     #             {'parent_node': 'Level2Category', 'target_node': 'RBSCategoryDescription',
#     #              'relationship': 'DESCRIBE_NANTURE_OF_RISK', 'value': 'Risk: Engineering issues'}
#     #         ]
#     #     },
#     #     {
#     #         'id': 'R36',
#     #         'project': 'SWD',
#     #         'label': 'RiskOpportunity',
#     #         'type': 'Risk',
#     #         'relationship_path': [
#     #             {'parent_node': 'RiskOpportunity', 'target_node': 'Category',
#     #              'relationship': 'BELONGS_TO_RISK_CATEGORY', 'value': 'Financial'},
#     #             {'parent_node': 'Category', 'target_node': 'Level1Category', 'relationship': 'LEVEL1_RISK_CATEGORY',
#     #              'value': 'Technical'},
#     #             {'parent_node': 'Level1Category', 'target_node': 'Level2Category',
#     #              'relationship': 'LEVEL2_RISK_CATEGORY', 'value': 'Design'},
#     #             {'parent_node': 'Level2Category', 'target_node': 'RBSCategoryDescription',
#     #              'relationship': 'DESCRIBE_NANTURE_OF_RISK', 'value': 'Risk: Funding uncertainty'}
#     #         ]
#     #     }
#     # ]
#
#     # Helper functions
#     def get_node_key(node_type, value):
#         return f"{node_type}::{value}"
#
#     def generate_random_position(level):
#         radius = level * 120 + random.uniform(-20, 20)
#         angle = random.uniform(0, 2 * math.pi)
#         return radius * math.cos(angle), radius * math.sin(angle)
#
#     # Color map per node type
#     color_map = {
#         'RiskOpportunity': '#AED6F1',
#         'Category': '#A3E4D7',
#         'Level1Category': '#F9E79F',
#         'Level2Category': '#F5CBA7',
#         'RBSCategoryDescription': '#D7BDE2'
#     }
#
#     # Initialize storage
#     nodes = {}
#     edges = []
#     edge_labels = []
#
#     # Process data
#     for entry in data:
#         root_type = entry['label']
#         root_id = entry['id']
#         root_key = get_node_key(root_type, root_id)
#
#         if root_key not in nodes:
#             nodes[root_key] = {
#                 'label': f"{root_type} ({root_id})",
#                 'type': root_type,
#                 'position': generate_random_position(0)
#             }
#
#         current_key = root_key
#
#         for i, rel in enumerate(entry['relationship_path']):
#             parent_type = rel['parent_node']
#             child_type = rel['target_node']
#             relation = rel['relationship']
#             child_value = f"{parent_type}:{rel['value']}"
#
#             child_key = get_node_key(child_type, child_value)
#
#             # Add child node if not already added
#             if child_key not in nodes:
#                 nodes[child_key] = {
#                     'label': child_value,
#                     'type': child_type,
#                     'position': generate_random_position(i + 1)
#                 }
#
#             # Add edge only once (allow duplicate edge labels)
#             edges.append((current_key, child_key))
#             edge_labels.append(relation)
#
#             current_key = child_key  # next parent is this
#
#     # Prepare node coordinates
#     node_x, node_y, node_labels, node_colors = [], [], [], []
#
#     for key, node in nodes.items():
#         x, y = node['position']
#         node_x.append(x)
#         node_y.append(y)
#         node_labels.append(node['label'])
#         node_colors.append(color_map.get(node['type'], '#CCCCCC'))
#
#     # Create node trace
#     node_trace = go.Scatter(
#         x=node_x,
#         y=node_y,
#         mode='markers+text',
#         marker=dict(size=40, color=node_colors, line=dict(width=1, color='black')),
#         text=node_labels,
#         textposition='top center',
#         hoverinfo='text'
#     )
#
#     # Create edge lines and labels
#     edge_traces = []
#     label_traces = []
#
#     for i, (src, dst) in enumerate(edges):
#         x0, y0 = nodes[src]['position']
#         x1, y1 = nodes[dst]['position']
#         edge_traces.append(go.Scatter(
#             x=[x0, x1],
#             y=[y0, y1],
#             mode='lines',
#             line=dict(color='gray', width=1),
#             hoverinfo='none',
#             showlegend=False
#         ))
#
#         # Mid-point for edge label
#         mx, my = (x0 + x1) / 2, (y0 + y1) / 2
#         label_traces.append(go.Scatter(
#             x=[mx],
#             y=[my],
#             text=[edge_labels[i]],
#             mode='text',
#             textfont=dict(size=10),
#             hoverinfo='none',
#             showlegend=False
#         ))
#
#     # Combine and display
#     fig = go.Figure(data=edge_traces + label_traces + [node_trace])
#     fig.update_layout(
#         title='Generic Risk Relationship Graph (Multiple Roots, No Duplication)',
#         title_x=0.5,
#         showlegend=False,
#         hovermode='closest',
#         margin=dict(b=20, l=5, r=5, t=40),
#         xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
#         yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
#     )
#     output_dir = "output"
#     os.makedirs(output_dir, exist_ok=True)
#     output_path = os.path.join(output_dir, "risk_graph_two.html")
#     fig.write_html(output_path)
#     return output_path
def transform_data(data):
    transformed = []

    for entry in data:
        p_id = entry['p_id']
        project = entry['project']
        label = entry['label']

        # Create chunks of (Category -> Description) pairs
        for i in range(0, len(entry['relationship_path']), 2):
            cat_item = entry['relationship_path'][i]
            desc_item = entry['relationship_path'][i + 1]

            cat_target = cat_item['target']
            desc_target = desc_item['target']

            rel_path = [
                {'parent_node': 'Category', 'target_node': 'L1 category', 'value': cat_target['l1_cat']},
                {'parent_node': 'L1 category', 'target_node': 'L2 category', 'value': cat_target['l2_cat']},
                {'parent_node': 'L2 category', 'target_node': 'RBSCategoryDescription',
                 'value': desc_target['desc'].split('.')[0]},  # short desc
                {'parent_node': 'RBSCategoryDescription', 'target_node': 'Risk_or_Opportunity',
                 'value': desc_target['risk_or_opportunity']}
            ]

            transformed.append({
                'Category': cat_target['name'],
                'p_id': p_id,
                'project': project,
                'label': label,
                'relationship_path': rel_path
            })
    return transformed


def generate_csv(data):
    rows = []
    for item in data:
        for step in item["relationship_path"]:
            rows.append({
                "p_id": item["p_id"],
                "project": item["project"],
                "label": item["label"],
                "category": item["Category"],
                "parent_node": step["parent_node"],
                "target_node": step["target_node"],
                "value": step["value"]
            })

    # CSV output filename
    rand_int = random.randint(10,100)
    output_path = os.path.join(os.getcwd(),f"output\\output_csv_{rand_int}.csv")

    # Write to CSV
    with open(output_path, mode="w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    import pandas as pd

    # Load the original CSV file
    df = pd.read_csv(output_path)

    # Group by p_id and project to build full relationship paths
    grouped = df.groupby(['p_id', 'project'])

    # Initialize containers for the required CSVs
    project_category_records = []
    category_l1_l2_records = []
    category_rbs_risk_records = []

    for (p_id, project), group in grouped:
        # Build a mapping of parent -> (child, value)
        path_map = dict(zip(group['parent_node'], zip(group['target_node'], group['value'])))
        category_map = dict(zip(group['parent_node'], zip(group['target_node'], group['category'])))
        l1_map = dict(zip(group['target_node'], zip(group['parent_node'], group['value'])))
        l2_map = dict(zip(group['target_node'], zip(group['parent_node'], group['value'])))
        risk_oppr_map = dict(zip(group['target_node'], zip(group['parent_node'], group['value'])))


        # Extract values
        category_val = category_map.get('Category', (None, None))[1]
        l1_val = l1_map.get('L1 category', (None, None))[1]
        l2_val = l2_map.get('L2 category', (None, None))[1]
        rbs_val = risk_oppr_map.get('RBSCategoryDescription', (None, None))[1]
        risk_val = risk_oppr_map.get('Risk_or_Opportunity', (None, None))[1]

        # Build records
        if category_val:
            project_category_records.append({
                'p_id': p_id,
                'project': project,
                'category': category_val
            })

        if category_val and l1_val and l2_val:
            category_l1_l2_records.append({
                'category': category_val,
                'L1 Category': l1_val,
                'L2 Category': l2_val
            })

        if category_val and rbs_val or risk_val:
            category_rbs_risk_records.append({
                'category': category_val,
                'rbs_description': rbs_val,
                'risk_or_opportunity': risk_val
            })

    # Convert to DataFrames
    df_project_category = pd.DataFrame(project_category_records)
    df_category_l1_l2 = pd.DataFrame(category_l1_l2_records)
    df_category_rbs_risk = pd.DataFrame(category_rbs_risk_records)

    # Save to CSV
    rand_num = random.randint(10,100)
    base_path = os.getcwd()
    path1 = os.path.join(base_path, f"output\\project_category_{rand_num}.csv")
    path2 = os.path.join(base_path, f"output\\category_l1_l2_{rand_num}.csv")
    path3 = os.path.join(base_path, f"output\\category_rbs_risk_{rand_num}.csv")

    df_project_category.to_csv(path1, index=False)
    df_category_l1_l2.to_csv(path2, index=False)
    df_category_rbs_risk.to_csv(path3, index=False)
    return output_path, path1, path2, path3


def gene_html_two(data):

        def get_node_key(node_type, value):
            return f"{node_type}::{value}"

        def generate_random_position(level):
            radius = level * 120 + random.uniform(-20, 20)
            angle = random.uniform(0, 2 * math.pi)
            return radius * math.cos(angle), radius * math.sin(angle)

        # Define distinct node colors
        color_map = {
            'RiskOpportunity': '#F5B7B1',  # Light red
            'Category': '#76D7C4',
            'Level1Category': '#F9E79F',
            'Level2Category': '#F5CBA7',
            'RBSCategoryDescription': '#BB8FCE'
        }

        # Track nodes and edges
        nodes = {}
        edges = []

        # Process data
        for entry in data:
            root_type = entry['label']
            root_id = entry['p_id']
            root_key = get_node_key(root_type, root_id)

            if root_key not in nodes:
                nodes[root_key] = {
                    'label': f"{root_type} ({root_id})",
                    'type': root_type,
                    'position': generate_random_position(0),
                    'is_root': True
                }

            current_key = root_key

            for i, rel in enumerate(entry['relationship_path']):
                parent_type = rel['parent_node']
                child_type = rel['target_node']
                relation = rel['relationship']
                child_value = f"{child_type}:{rel['value']}"
                child_key = get_node_key(child_type, child_value)

                if child_key not in nodes:
                    nodes[child_key] = {
                        'label': child_value,
                        'type': child_type,
                        'position': generate_random_position(i + 1),
                        'is_root': False
                    }

                # Always connect the current to existing/created child
                edges.append((current_key, child_key))
                current_key = child_key

        # Prepare node visuals
        node_x, node_y, node_text, node_colors, node_display_text = [], [], [], [], []

        for key, node in nodes.items():
            x, y = node['position']
            node_x.append(x)
            node_y.append(y)
            node_text.append(node['label'])  # hover
            node_display_text.append(node['label'] if node['is_root'] else "")  # only show label for root
            node_colors.append(color_map.get(node['type'], '#CCCCCC'))

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers+text',
            marker=dict(size=40, color=node_colors, line=dict(width=1, color='black')),
            text=node_display_text,
            textposition='top center',
            hovertext=node_text,
            hoverinfo='text',
            name='Nodes'
        )

        # Create edges
        edge_traces = []
        for src, dst in edges:
            x0, y0 = nodes[src]['position']
            x1, y1 = nodes[dst]['position']
            edge_traces.append(go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode='lines',
                line=dict(color='gray', width=1),
                hoverinfo='none',
                showlegend=False
            ))

        # Plot figure
        fig = go.Figure(data=edge_traces + [node_trace])
        fig.update_layout(
            title='Risk Relationship Graph',
            title_x=0.5,
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )

        # Export to HTML with custom draggable legend
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "risk_graph_two.html")

        # Get HTML body
        fig_html = fig.to_html(include_plotlyjs='cdn', full_html=False)

        # Build unique legend HTML
        legend_html_entries = []
        used_colors = set()
        for node_type, color in color_map.items():
            if color not in used_colors:
                legend_html_entries.append(
                    f'<div style="margin-bottom:4px;"><span style="display:inline-block;width:15px;height:15px;background-color:{color};margin-right:8px;border:1px solid black;"></span>{node_type}</div>')
                used_colors.add(color)

        draggable_legend_html = f"""
        <div id="custom-legend" style="position: absolute; top: 60px; left: 30px; background: #fff; padding: 10px; border: 1px solid #ccc; border-radius: 5px; cursor: move; box-shadow: 2px 2px 8px rgba(0,0,0,0.1); z-index: 1000;">
            <strong>Node Legend</strong>
            <hr style="margin:4px 0;">
            {''.join(legend_html_entries)}
        </div>

        <script>
        // Drag logic for legend
        const legend = document.getElementById('custom-legend');
        let isDragging = false, offsetX, offsetY;

        legend.addEventListener('mousedown', function(e) {{
            isDragging = true;
            offsetX = e.clientX - legend.offsetLeft;
            offsetY = e.clientY - legend.offsetTop;
        }});

        document.addEventListener('mousemove', function(e) {{
            if (isDragging) {{
                legend.style.left = (e.clientX - offsetX) + 'px';
                legend.style.top = (e.clientY - offsetY) + 'px';
            }}
        }});

        document.addEventListener('mouseup', function() {{
            isDragging = false;
        }});
        </script>
        """

        full_html = f"""
        <html>
        <head>
            <meta charset="utf-8" />
            <title>Risk Graph</title>
            <style>body {{ margin:0; }}</style>
        </head>
        <body>
            {fig_html}
            {draggable_legend_html}
        </body>
        </html>
        """

        with open(output_path, "w") as f:
            f.write(full_html)

        return output_path


def gene_html_three(data):
    transformed = transform_data(data)
    node_labels = {}
    node_colors = {}
    edges = []

    # Color configuration
    final_colors = {"0": "lightcoral", "1": "lightgreen"}
    palette = [
        "#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A",
        "#19D3F3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52"
    ]
    intermediate_colors = {}
    # project_color = "#000000"
    project_color = "grey"
    palette_idx = 0

    def get_node_id(node_type, value):
        return hashlib.md5(f"{node_type}:{value}".encode()).hexdigest()

    # Build nodes & edges
    for entry in transformed:
        path = entry['relationship_path']
        project = entry['project']

        for i, step in enumerate(path):
            parent_type = step["parent_node"]
            parent_val = path[i - 1]["value"] if i > 0 else entry["Category"]
            child_type = step["target_node"]
            child_val = step["value"]

            parent_id = get_node_id(parent_type, parent_val)
            if parent_id not in node_labels:
                node_labels[parent_id] = f"{parent_type}: {parent_val}"
                if parent_type not in intermediate_colors:
                    intermediate_colors[parent_type] = palette[palette_idx % len(palette)]
                    palette_idx += 1
                node_colors[parent_id] = intermediate_colors[parent_type]

            child_id = get_node_id(child_type, child_val)
            if child_id not in node_labels:
                node_labels[child_id] = f"{child_type}: {child_val}"
                if child_type == "Risk_or_Opportunity":
                    node_colors[child_id] = final_colors.get(child_val, "grey")
                else:
                    if child_type not in intermediate_colors:
                        intermediate_colors[child_type] = palette[palette_idx % len(palette)]
                        palette_idx += 1
                    node_colors[child_id] = intermediate_colors[child_type]

            edges.append((parent_id, child_id))

            if i == len(path) - 1:
                project_id = get_node_id("Project", project)
                if project_id not in node_labels:
                    node_labels[project_id] = f"Project: {project}"
                    node_colors[project_id] = project_color
                edges.append((child_id, project_id))

    # Auto-layout nodes
    node_ids = list(node_labels.keys())
    type_layers = defaultdict(list)
    node_positions = {}
    layer_offset = defaultdict(int)

    for node_id in node_ids:
        label = node_labels[node_id]
        node_type = label.split(":")[0]
        type_layers[node_type].append(node_id)

    # Adjust root node spacing
    x_gap = 300
    y_gap = 120
    root_nodes = type_layers['Category']
    root_spacing = x_gap * 1.5
    for i, root_id in enumerate(root_nodes):
        node_positions[root_id] = (i * root_spacing, 0)

    # Assign positions for other layers
    x_positions = {}
    for i, node_type in enumerate(type_layers):
        if node_type == 'Category':
            continue
        x = (i + 1) * x_gap + len(root_nodes) * root_spacing / 2
        for j, node_id in enumerate(type_layers[node_type]):
            node_positions[node_id] = (x, -j * y_gap)

    # Plot edges
    edge_x, edge_y = [], []
    for src, tgt in edges:
        x0, y0 = node_positions[src]
        x1, y1 = node_positions[tgt]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color="#888"),
        hoverinfo='none',
        mode='lines'
    )

    # Plot nodes (no text shown directly)
    node_x, node_y, node_color, node_text = [], [], [], []
    for node_id in node_ids:
        x, y = node_positions[node_id]
        node_x.append(x)
        node_y.append(y)
        node_color.append(node_colors[node_id])
        node_text.append(node_labels[node_id])

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers',
        text=node_text,
        hoverinfo='text',
        marker=dict(
            color=node_color,
            size=30,
            line_width=2
        )
    )

    # Legend items
    legend_items = []
    used_legend_colors = set()

    legend_items += [
        go.Scatter(
            x=[None], y=[None],
            mode='markers',
            marker=dict(size=15, color="lightgreen"),
            legendgroup="Risk1",
            showlegend=True,
            name="Risk_or_Opportunity: 1"
        ),
        go.Scatter(
            x=[None], y=[None],
            mode='markers',
            marker=dict(size=15, color="lightcoral"),
            legendgroup="Risk0",
            showlegend=True,
            name="Risk_or_Opportunity: 0"
        )
    ]
    for node_type, color in intermediate_colors.items():
        if color in used_legend_colors: continue
        legend_items.append(
            go.Scatter(
                x=[None], y=[None],
                mode='markers',
                marker=dict(size=15, color=color),
                legendgroup=node_type,
                showlegend=True,
                name=node_type
            )
        )
        used_legend_colors.add(color)

    legend_items.append(
        go.Scatter(
            x=[None], y=[None],
            mode='markers',
            marker=dict(size=15, color=project_color),
            name='Project',
            showlegend=True
        )
    )

    # Final figure
    fig = go.Figure(data=[edge_trace, node_trace] + legend_items,
                    layout=go.Layout(
                        title='Project Risk Relationship Graph',
                        showlegend=True,
                        hovermode='closest',
                        dragmode='pan',
                        margin=dict(b=20, l=5, r=5, t=40),
                        legend=dict(
                            bgcolor='rgba(255,255,255,0.9)',
                            bordercolor='grey',
                            borderwidth=1,
                            xanchor="left",
                            x=1.05,
                            y=1,
                            itemsizing='trace'
                        ),
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                    ))
    rand_int = random.randint(10,100)
    output_graph_path = os.path.join(os.getcwd(), f"output\\project_risk_{rand_int}.html")
    fig.write_html(output_graph_path)
    output_csv_path,p1,p2,p3 = generate_csv(transformed)

    return output_graph_path, output_csv_path,p1,p2,p3