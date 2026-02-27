from ete3 import Tree
import random

# Load tree from file
tree_file = "felidae.nh"
t = Tree(tree_file, format=1)

# Define subroots: nodes 2 and 33
subroot_ids = ["2", "33"]
subroots = [node for node in t.traverse() if node.name in subroot_ids]

# Get all nodes under the subroots (excluding the subroot itself)
nodes_under_subroots = []
for sr in subroots:
    nodes_under_subroots.extend([n for n in sr.traverse() if n != sr])

# Ask user for mode
mode_input = input("Choose mode ('1'=1 gain 1 loss, '2'=2 gains 0 losses, '3'=2 gains 1 loss): ").strip()
if mode_input not in ["1", "2", "3"]:
    print("Invalid choice. Please type '1', '2', or '3'.")
    exit()

true_count = 0
total_runs = 0
last_stable_value = None
stability_threshold = 5
stable_counter = 0
min_runs = 1000

def is_descendant(ancestor, descendant):
    """Return True if descendant is below ancestor in the tree."""
    return ancestor in descendant.get_ancestors()

while True:
    total_runs += 1

    if mode_input in ["1", "2"]:
        # Pick 2 nodes for previous options
        n1, n2 = random.sample(nodes_under_subroots, 2)

        path1 = set(n.name for n in n1.get_ancestors())
        path1.add(n1.name)
        path2 = set(n.name for n in n2.get_ancestors())
        path2.add(n2.name)

        if mode_input == "1":
            if path1 <= path2:
                true_count += 1
        elif mode_input == "2":
            if n1.up is not None:
                parent = n1.up
                siblings = [c for c in parent.children if c != n1]
                for s in siblings:
                    sibling_path = set(s.name for s in s.get_ancestors())
                    sibling_path.add(s.name)
                    if sibling_path <= path2:
                        true_count += 1
                        break

    elif mode_input == "3":
        # Pick 3 nodes
        n1, n2, n3 = random.sample(nodes_under_subroots, 3)
        nodes = [n1, n2, n3]

        # Randomly choose loss position
        loss_pos = random.randint(1, 3)
        loss_node = nodes[loss_pos-1]
        gain_nodes = [n for i, n in enumerate(nodes) if i != loss_pos-1]

        result = False

        if loss_pos == 1:
            # Both other nodes must be below loss node and not ancestor/descendant of each other
            if all(is_descendant(loss_node, g) for g in gain_nodes):
                if not is_descendant(gain_nodes[0], gain_nodes[1]) and not is_descendant(gain_nodes[1], gain_nodes[0]):
                    result = True
        elif loss_pos == 2:
            # First node must be ancestor of second, third can be descendant of second or not descendant of first
            if is_descendant(n1, n2):
                third_node = n3
                if is_descendant(n2, third_node) or not is_descendant(n1, third_node):
                    result = True
        elif loss_pos == 3:
            # Third node must be descendant of first or second, first and second not ancestor/descendant
            if is_descendant(n1, n3) or is_descendant(n2, n3):
                if not is_descendant(n1, n2) and not is_descendant(n2, n1):
                    result = True

        if result:
            true_count += 1

    current_prop = round(true_count / total_runs, 2)

    if total_runs >= min_runs:
        if last_stable_value == current_prop:
            stable_counter += 1
        else:
            stable_counter = 0
            last_stable_value = current_prop

        if stable_counter >= stability_threshold:
            print(f"Stable proportion reached: {current_prop} after {total_runs} runs")
            break

# Print consistency message
if current_prop > 0.05:
    print(f"Option {mode_input} is consistent!")
else:
    print(f"Option {mode_input} is NOT consistent!")