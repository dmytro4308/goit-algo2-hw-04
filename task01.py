import networkx as nx
import pandas as pd

# 1. Створення графа
G = nx.DiGraph()

# Додавання ребер та пропускних здатностей згідно з таблицею
edges = [
    ('Термінал 1', 'Склад 1', 25), ('Термінал 1', 'Склад 2', 20), ('Термінал 1', 'Склад 3', 15),
    ('Термінал 2', 'Склад 3', 15), ('Термінал 2', 'Склад 4', 30), ('Термінал 2', 'Склад 2', 10),
    ('Склад 1', 'Магазин 1', 15), ('Склад 1', 'Магазин 2', 10), ('Склад 1', 'Магазин 3', 20),
    ('Склад 2', 'Магазин 4', 15), ('Склад 2', 'Магазин 5', 10), ('Склад 2', 'Магазин 6', 25),
    ('Склад 3', 'Магазин 7', 20), ('Склад 3', 'Магазин 8', 15), ('Склад 3', 'Магазин 9', 10),
    ('Склад 4', 'Магазин 10', 20), ('Склад 4', 'Магазин 11', 10), ('Склад 4', 'Магазин 12', 15),
    ('Склад 4', 'Магазин 13', 5), ('Склад 4', 'Магазин 14', 10)
]
G.add_weighted_edges_from(edges, weight='capacity')

# Додавання Супер-джерела та Супер-стоку для роботи алгоритму
for t in ['Термінал 1', 'Термінал 2']: 
    G.add_edge('SuperSource', t, capacity=float('inf'))
for s in [f'Магазин {i}' for i in range(1, 15)]: 
    G.add_edge(s, 'SuperSink', capacity=float('inf'))

# 2. Виконання алгоритму Едмондса-Карпа
flow_value, flow_dict = nx.maximum_flow(G, 'SuperSource', 'SuperSink', flow_func=nx.algorithms.flow.edmonds_karp)
print(f"Максимальний потік у мережі: {flow_value} одиниць\n")

# 3. Розподіл потоків для підсумкової таблиці
results = []
for w in ['Склад 1', 'Склад 2', 'Склад 3', 'Склад 4']:
    t1_in = flow_dict['Термінал 1'].get(w, 0)
    t2_in = flow_dict['Термінал 2'].get(w, 0)
    
    for s in [f'Магазин {i}' for i in range(1, 15)]:
        outflow = flow_dict[w].get(s, 0)
        if outflow > 0:
            take_t1 = min(t1_in, outflow)
            if take_t1 > 0:
                results.append(('Термінал 1', s, take_t1))
                t1_in -= take_t1
                outflow -= take_t1
            take_t2 = min(t2_in, outflow)
            if take_t2 > 0:
                results.append(('Термінал 2', s, take_t2))
                t2_in -= take_t2
                outflow -= take_t2


df = pd.DataFrame(results, columns=['Термінал', 'Магазин', 'Фактичний Потік (одиниць)'])

df = df.sort_values(by=['Термінал', 'Магазин'], key=lambda col: col.map(lambda x: int(x.split()[1]))).reset_index(drop=True)

print(df.to_string(index=False))