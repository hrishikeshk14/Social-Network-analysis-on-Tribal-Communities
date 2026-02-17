
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

plt.style.use("dark_background")

#PRE DEFINING THEMES

BG_COLOR = "#121212"
PANEL_COLOR = "#1e1e1e"
TEXT_COLOR = "white"
ENTRY_BG = "#2b2b2b"

# GLOBAL VARIABLES

G_real = None
G_syn = None
stored_params = {}
canvas = None


# LOADING SURVEY DATA

def load_survey():
    global G_real, stored_params

    file = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
    if not file:
        return

    df = pd.read_excel(file)
    G = nx.Graph()

    for _, row in df.iterrows():
        G.add_node(
            row["Respondent_ID"],
            gender=row.get("Gender", "Unknown"),
            role=row.get("Role", "Unknown")
        )

        for col in ["Help_Food", "Help_Health", "Help_Conflict"]:
            if isinstance(row[col], str) and row[col].startswith("R"):
                G.add_edge(row["Respondent_ID"], int(row[col][1:]))

    stored_params["avg_degree"] = sum(dict(G.degree()).values()) / G.number_of_nodes()
    stored_params["clustering"] = nx.average_clustering(G)

    G_real = G
    draw_graph(G_real, graph_frame_real)
    update_graph_properties(G_real)


# SYNTHETIC NETWORK GENERATION

def generate_synthetic():
    global G_syn

    if not stored_params:
        messagebox.showerror("Error", "Load survey first")
        return

    N = int(entry_nodes.get())
    avg_deg = stored_params["avg_degree"]

    degree_seq = [int(avg_deg)] * N
    if sum(degree_seq) % 2 != 0:
        degree_seq[0] += 1

    G_temp = nx.configuration_model(degree_seq)
    G_temp = nx.Graph(G_temp)
    G_temp.remove_edges_from(nx.selfloop_edges(G_temp))

    roles = list(set(nx.get_node_attributes(G_real, "role").values()))
    genders = list(set(nx.get_node_attributes(G_real, "gender").values()))

    for i, n in enumerate(G_temp.nodes()):
        G_temp.nodes[n]["role"] = roles[i % len(roles)]
        G_temp.nodes[n]["gender"] = genders[i % len(genders)]

    G_syn = G_temp
    draw_graph(G_syn, graph_frame_syn)
    update_graph_properties(G_syn)


# DRAWING GRAPH

def draw_graph(G, frame):
    global canvas

    if G is None:
        return

    fig, ax = plt.subplots(figsize=(8,6))
    pos = nx.spring_layout(G, seed=42)

    mode = color_mode.get()

    #SELECTING ATTRIBUTE 
    if mode == "role":
        attr = nx.get_node_attributes(G, "role")

    elif mode == "gender":
        attr = nx.get_node_attributes(G, "gender")

    else:
        comms = list(nx.community.greedy_modularity_communities(G))
        attr = {}
        for i, c in enumerate(comms):
            for n in c:
                attr[n] = f"Community {i+1}"

    # MAPPING COLORS

    unique_vals = sorted(list(set(attr.values())))
    color_map = {v: i for i, v in enumerate(unique_vals)}

    cmap = plt.cm.Set3
    colors = [color_map[attr[n]] for n in G.nodes()]

    nx.draw(
        G, pos,
        node_color=colors,
        cmap=cmap,
        node_size=500,
        with_labels=True,
        ax=ax
    )

    legend_box.config(state="normal")
    legend_box.delete("1.0", tk.END)

    legend_box.insert(tk.END, "DETAILED LEGEND\n\n")

    total_nodes = len(G.nodes())

    # Count distribution
    value_counts = {}
    for v in attr.values():
        value_counts[v] = value_counts.get(v, 0) + 1

    for val in unique_vals:

        idx = color_map[val]
        rgb = cmap(idx)  
        hex_color = "#{:02x}{:02x}{:02x}".format(
            int(rgb[0]*255),
            int(rgb[1]*255),
            int(rgb[2]*255)
        )

        # Create colored tag
        tag_name = f"color_{val}"
        legend_box.tag_config(tag_name, foreground=hex_color)

        count = value_counts[val]
        percent = (count / total_nodes) * 100

        legend_box.insert(tk.END, "■ ", tag_name)
        legend_box.insert(
            tk.END,
            f"{val}\n   Nodes : {count}\n   Share : {percent:.1f}%\n\n"
        )

    legend_box.config(state="disabled")

    # DRAW GRAPH 
    for widget in frame.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()

    toolbar = NavigationToolbar2Tk(canvas, frame)
    toolbar.update()

    canvas.get_tk_widget().pack()


# ADVANCED SOCIAL ANALYSIS USING RULE BASED SYSTEM

def update_graph_properties(G):

    nodes = G.number_of_nodes()
    edges = G.number_of_edges()

    avg_degree = sum(dict(G.degree()).values()) / nodes
    density = nx.density(G)
    clustering = nx.average_clustering(G)

    # Path length safe calculation
    if nx.is_connected(G):
        path_length = nx.average_shortest_path_length(G)
    else:
        path_length = None

    communities = list(nx.community.greedy_modularity_communities(G))
    num_communities = len(communities)

    deg_cent = nx.degree_centrality(G)
    bet_cent = nx.betweenness_centrality(G)

    hub = max(deg_cent, key=deg_cent.get)
    bridge = max(bet_cent, key=bet_cent.get)


    desc = []

    # ===== COMMUNITY COHESION =====
    if clustering > 0.65:
        desc.append(
            "• Extremely strong clan-level bonding. Social trust and kinship networks dominate daily survival strategies."
        )

    elif clustering > 0.45:
        desc.append(
            "• Moderate bonding observed. Households likely maintain cooperative resource sharing structures."
        )

    else:
        desc.append(
            "• Weak local bonding. Community may rely more on institutional or external support."
        )

    # ===== INFORMATION FLOW =====
    if path_length:
        if path_length < 2.2:
            desc.append(
                "• Information and emergency aid can spread very rapidly across the village."
            )
        elif path_length < 3:
            desc.append(
                "• Information spreads moderately fast with some dependency on intermediaries."
            )
        else:
            desc.append(
                "• Communication pathways are long. Risk of delayed emergency response exists."
            )

    # ===== SOCIAL DEPENDENCY =====
    if density > 0.30:
        desc.append(
            "• Highly interconnected survival ecosystem. Collective decision making likely dominates."
        )
    elif density < 0.10:
        desc.append(
            "• Sparse interaction network. Survival structures likely depend on few key households."
        )

    # ===== LEADERSHIP STRUCTURE =====
    if deg_cent[hub] > 0.35:
        desc.append(
            f"• Node {hub} is a dominant leadership or coordination authority. Removal could destabilize social governance."
        )
    elif deg_cent[hub] > 0.20:
        desc.append(
            f"• Node {hub} is a strong influencer with high social connectivity."
        )

    # ===== MEDIATION & CONFLICT RESOLUTION =====
    if bet_cent[bridge] > 0.20:
        desc.append(
            f"• Node {bridge} is a primary inter-clan mediator. Likely involved in conflict resolution or ritual bridging."
        )
    elif bet_cent[bridge] > 0.10:
        desc.append(
            f"• Node {bridge} supports inter-group communication channels."
        )

    # ===== SOCIAL SEGMENTATION =====
    if num_communities >= 4:
        desc.append(
            "• Highly segmented clan or occupational substructures detected. Social cohesion may vary between groups."
        )
    elif num_communities > 1:
        desc.append(
            "• Multiple kinship or ritual subgroups exist indicating layered governance."
        )

    # ===== RESILIENCE ANALYSIS =====
    centralization = max(deg_cent.values())

    if centralization > 0.45:
        desc.append(
            "• Network is centralized. Loss of key individuals may cause systemic breakdown."
        )
    elif centralization < 0.15:
        desc.append(
            "• Strongly decentralized system. Community likely resilient to migration or mortality."
        )

    # ===== KNOWLEDGE TRANSMISSION =====
    if clustering > 0.55 and density > 0.20:
        desc.append(
            "• Traditional ecological knowledge and cultural rituals likely transmitted through tight family networks."
        )

    # ===== DISASTER RESPONSE CAPACITY =====
    if clustering > 0.5 and path_length and path_length < 2.5:
        desc.append(
            "• Community shows strong adaptive disaster-response capacity due to cohesive and fast communication network."
        )

    if not desc:
        desc.append(
            "• Network shows balanced cooperative but flexible social organisation."
        )

    # ---------------------------------------------------
    # DISPLAY OUTPUT
    # ---------------------------------------------------

    property_box.delete("1.0", tk.END)
    property_box.insert(tk.END, f"""
NETWORK METRICS

Nodes: {nodes}
Edges: {edges}
Average Degree: {avg_degree:.2f}
Density: {density:.3f}
Clustering Coefficient: {clustering:.3f}
Average Path Lensgth: {path_length if path_length else 'Disconnected Network'}
Communities: {num_communities}

Key Hub Node: {hub}
Primary Bridge Node: {bridge}
""")

    implication_box.delete("1.0", tk.END)
    implication_box.insert(tk.END, "\n\n".join(desc))

# -----------------------------
# GUI
# -----------------------------
root = tk.Tk()
root.title("Tribal Network Analyzers")
root.geometry("1400x800")
root.configure(bg=BG_COLOR)

main_frame = tk.Frame(root, bg=BG_COLOR)
main_frame.pack(fill="both", expand=True)

# LEFT PANEL
left_panel = tk.Frame(main_frame, bg=PANEL_COLOR, width=380)
left_panel.pack(side="left", fill="y", padx=10, pady=10)

# RIGHT PANEL
right_panel = tk.Frame(main_frame, bg=BG_COLOR)
right_panel.pack(side="right", fill="both", expand=True)

# Tabs
notebook = ttk.Notebook(right_panel)
notebook.pack(fill="both", expand=True)

tab_real = tk.Frame(notebook, bg=BG_COLOR)
tab_syn = tk.Frame(notebook, bg=BG_COLOR)

notebook.add(tab_real, text="Real Network")
notebook.add(tab_syn, text="Synthetic Network")

graph_frame_real = tk.Frame(tab_real, bg=BG_COLOR)
graph_frame_real.place(relx=0.5, rely=0.5, anchor="center")

graph_frame_syn = tk.Frame(tab_syn, bg=BG_COLOR)
graph_frame_syn.place(relx=0.5, rely=0.5, anchor="center")

# LEFT CONTENT
tk.Label(left_panel, text="Tribal Network Analyzer",
         fg=TEXT_COLOR, bg=PANEL_COLOR,
         font=("Arial", 18, "bold")).pack(pady=10)

tk.Button(left_panel, text="Load Survey Excel",
          command=load_survey).pack(pady=10)

property_box = tk.Text(left_panel, height=12, width=42,
                       bg=ENTRY_BG, fg="white")
property_box.pack(pady=5)

tk.Label(left_panel, text="Social Implications of the Network",
         fg=TEXT_COLOR, bg=PANEL_COLOR).pack()

implication_box = tk.Text(left_panel, height=8, width=42,
                          bg=ENTRY_BG, fg="#00FFAA")
implication_box.pack(pady=5)

tk.Label(left_panel, text="Legend",
         fg=TEXT_COLOR, bg=PANEL_COLOR).pack()

legend_box = tk.Text(left_panel, height=6, width=42,
                     bg=ENTRY_BG, fg="#FFD700")
legend_box.pack(pady=5)

tk.Label(left_panel, text="Synthetic Node Count",
         fg=TEXT_COLOR, bg=PANEL_COLOR).pack()

entry_nodes = tk.Entry(left_panel, bg=ENTRY_BG, fg="white", justify="center")
entry_nodes.insert(0, "30")
entry_nodes.pack()

tk.Button(left_panel, text="Generate Synthetic Network",
          command=generate_synthetic, bg="#4CAF50").pack(pady=10)

color_mode = tk.StringVar(value="role")

tk.OptionMenu(left_panel, color_mode,
              "role", "gender", "community",
              command=lambda _:
              draw_graph(G_syn if G_syn else G_real,
                         graph_frame_syn if G_syn else graph_frame_real)
              ).pack()

root.mainloop()
