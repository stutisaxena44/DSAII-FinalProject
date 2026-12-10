
import time
import sys

sys.setrecursionlimit(10000)


# ==========================================
# # Each node stores one value and links to its left and right child nodes.
# # The AVL node also stores its height so balance can be checked efficiently.
# 1. NODE CLASSES
# ==========================================


# creates a node 
class BSTNode:
    def __init__(self, value): # init is a special method called when object is created
        self.data = value
        self.left = None
        self.right = None


class AVLNode:
    def __init__(self, value):
        self.data = value
        self.left = None
        self.right = None
        self.height = 1


# ==========================================
# # BST insertion follows the ordering rule: smaller values go left, larger values go right.
# # The recursive call continues until an empty child position is found.
# 2. BINARY SEARCH TREE
# ==========================================


def insert_bst(root, value):
    if root is None:   #checks whether current position is empty
        return BSTNode(value), True

    if value < root.data: #if it is smaller moves to left
        root.left, inserted = insert_bst(root.left, value) #recursion- function calling itself
    elif value > root.data: #if it is greater moves to the right
        root.right, inserted = insert_bst(root.right, value)
    else:
        return root, False 
    #if equal then ignore the duplicate
    return root, inserted


# Recursively calculates the height; an empty tree has height zero.
def bst_height(root): 
    if root is None:
        return 0

    return 1 + max(bst_height(root.left),
                   bst_height(root.right))

# # Search follows one branch at a time, using the BST ordering to choose the next node.
# # The comparison counter records how many nodes were checked.
# SEARCHING

# while is used here because searching can be done by repeatedly updating the current node
def bst_search(root, value):
    comparisons = 0

    while root:
        comparisons += 1 # counts how many nodes we have checked 

        if value == root.data:
            return True, comparisons
        elif value < root.data:
            root = root.left
        else:
            root = root.right

    return False, comparisons


# Inorder traversal visits left, node, then right, producing sorted BST values.
def bst_inorder(root):
    if root is None:
        return []

    return (bst_inorder(root.left) + [root.data]
            + bst_inorder(root.right))


# Validates every node against the allowed value range, not just its parent.
def check_bst(root, low=float("-inf"), high=float("inf")):
    if root is None:
        return True

    if not low < root.data < high:
        return False

    return (check_bst(root.left, low, root.data)
            and check_bst(root.right, root.data, high))


# ==========================================
# # AVL trees use stored node heights to keep the tree balanced after insertion.
# # The balance factor is the left subtree height minus the right subtree height.
# 3. AVL TREE
# ==========================================

# Returns the height already stored in an AVL node, or zero for an empty link.
def height(root):
    if root is None:
        return 0
    return root.height


# A balance factor from -1 to +1 means this node is AVL-balanced.
def balance_factor(root):
    if root is None:
        return 0

    return height(root.left) - height(root.right)


# Recalculates a node's height from the heights of its two children.
def update_height(root):
    root.height = 1 + max(height(root.left),
                          height(root.right))


# # A right rotation moves the left child up and reconnects the middle subtree.
# # Heights are updated from the lower node upward after links are changed.
# LL CASE: RIGHT ROTATION

def right_rotate(y):
    x = y.left
    middle = x.right

    x.right = y
    y.left = middle

    update_height(y)
    update_height(x)

    return x


# # A left rotation moves the right child up and reconnects the middle subtree.
# # Updating heights after the pointer changes keeps stored heights accurate.
# RR CASE: LEFT ROTATION

def left_rotate(x):
    y = x.right
    middle = y.left

    y.left = x
    x.right = middle

    update_height(x)
    update_height(y)

    return y


# # AVL insertion first uses BST ordering, then updates heights while recursion returns.
# # If a node becomes unbalanced, one of the four rotation cases restores balance.
# AVL INSERTION

def insert_avl(root, value):
    if root is None:
        return AVLNode(value), "None", True

    if value < root.data:
        root.left, rotation, inserted = insert_avl(
            root.left, value
        )

    elif value > root.data:
        root.right, rotation, inserted = insert_avl(
            root.right, value
        )

    else:
        return root, "None", False

    if not inserted:
        return root, "None", False

    update_height(root)
    balance = balance_factor(root)

    # LL CASE
    if balance > 1 and value < root.left.data:
        return right_rotate(root), "LL", True

    # RR CASE
    if balance < -1 and value > root.right.data:
        return left_rotate(root), "RR", True

    # LR CASE
    if balance > 1 and value > root.left.data:
        root.left = left_rotate(root.left)
        return right_rotate(root), "LR", True

    # RL CASE
    if balance < -1 and value < root.right.data:
        root.right = right_rotate(root.right)
        return left_rotate(root), "RL", True

    return root, rotation, True


# Uses the same branch-by-branch search logic as the ordinary BST.
def avl_search(root, value):
    comparisons = 0

    while root:
        comparisons += 1

        if value == root.data:
            return True, comparisons
        elif value < root.data:
            root = root.left
        else:
            root = root.right

    return False, comparisons


# Produces the AVL values in ascending order using inorder traversal.
def avl_inorder(root):
    if root is None:
        return []

    return (avl_inorder(root.left) + [root.data]
            + avl_inorder(root.right))


# Builds a readable inorder list showing each node and its balance factor.
def display_balance(root):
    if root is None:
        return []

    return (display_balance(root.left)
            + [f"{root.data}(BF={balance_factor(root)})"]
            + display_balance(root.right))


# Checks ordering, subtree balance, and whether each stored height is correct.
def check_avl(root, low=float("-inf"), high=float("inf")):
    if root is None:
        return True, 0

    if not low < root.data < high:
        return False, 0

    left_valid, left_height = check_avl(
        root.left, low, root.data
    )

    right_valid, right_height = check_avl(
        root.right, root.data, high
    )

    actual_height = 1 + max(left_height, right_height)

    balanced = abs(left_height - right_height) <= 1
    correct_height = root.height == actual_height

    valid = (left_valid and right_valid
             and balanced and correct_height)

    return valid, actual_height


# ==========================================
# # These functions print the tree structure and useful traversal/height information.
# 4. DISPLAY TREES
# ==========================================

# Prints the right subtree first so the sideways tree is easy to read.
def display_tree(root, space=0):
    if root is None:
        return

    display_tree(root.right, space + 5)
    print(" " * space + str(root.data))
    display_tree(root.left, space + 5)


def display_trees(bst_root, avl_root):
    print("\n========== ORDINARY BST ==========")

    if bst_root is None:
        print("Tree is empty")
    else:
        display_tree(bst_root)

    print("Inorder Traversal:", bst_inorder(bst_root))
    print("BST Height:", bst_height(bst_root))

    print("\n========== AVL TREE ==========")

    if avl_root is None:
        print("Tree is empty")
    else:
        display_tree(avl_root)

    print("Inorder Traversal:", avl_inorder(avl_root))
    print("AVL Height:", height(avl_root))
    print("Balance Factors:", ", ".join(display_balance(avl_root)))


# ==========================================
# # Each test includes input values and, where specified, the expected AVL root value.
# 5. TEST CASES
# ==========================================

test_cases = [
    ("LL Rotation", [30, 20, 10], 20),
    ("RR Rotation", [10, 20, 30], 20),
    ("LR Rotation", [30, 10, 20], 20),
    ("RL Rotation", [10, 30, 20], 20),
    ("Sorted Input", [10, 20, 30, 40, 50, 60], None),
    ("Reverse Input", [60, 50, 40, 30, 20, 10], None),
    ("Single Node", [10], 10),
    ("Empty Input", [], None),
    ("Duplicate Values", [10, 20, 20, 30, 10], None),
    ("Negative and Mixed", [0, -10, 10, -20, -5, 5, 20], None)
]


# Builds fresh BST and AVL trees for each case, then checks their correctness.
def build_unbalanced_demo_tree(values):
    # Rebuilds the insertion shape without rotations to show what needs balancing.
    root = None
    for value in values:
        if root is None:
            root = AVLNode(value)
            continue
        current = root
        while True:
            if value < current.data:
                if current.left is None:
                    current.left = AVLNode(value)
                    break
                current = current.left
            elif value > current.data:
                if current.right is None:
                    current.right = AVLNode(value)
                    break
                current = current.right
            else:
                break
    return root


def actual_balance_factors(root):
    # Calculates balance factors from the displayed tree structure.
    def subtree_height(node):
        if node is None:
            return 0
        return 1 + max(subtree_height(node.left), subtree_height(node.right))
    if root is None:
        return []
    return (actual_balance_factors(root.left)
            + [f"{root.data}(BF={subtree_height(root.left) - subtree_height(root.right)})"]
            + actual_balance_factors(root.right))


def run_tests():
    results = []

    print("\n========== TEST CASE RESULTS ==========\n")

    for name, values, expected_root in test_cases:
        bst_root = None
        avl_root = None

        rotation_steps = []
        for value in values:
            bst_root, _ = insert_bst(bst_root, value)
            avl_root, rotation, inserted = insert_avl(avl_root, value)
            if inserted and rotation != "None":
                rotation_steps.append((value, rotation))

        # Show the unbalanced insertion shape beside the final balanced AVL tree.
        if name in ("LL Rotation", "RR Rotation", "LR Rotation", "RL Rotation"):
            before_root = build_unbalanced_demo_tree(values)
            print(f"\\n--- {name}: before-and-after rotation proof ---")
            print("Insertion order:", values)
            print("Before rotation (unbalanced insertion shape):")
            display_tree(before_root)
            print("Before balance factors:", ", ".join(actual_balance_factors(before_root)))
            for inserted_value, rotation_name in rotation_steps:
                print(f"Rotation performed after inserting {inserted_value}: {rotation_name}")
            print("After rotation (balanced AVL tree):")
            display_tree(avl_root)
            after_factors = display_balance(avl_root)
            print("After balance factors:", ", ".join(after_factors))
            valid_factors = all(
                int(item.split("BF=")[1].rstrip(")")) in (-1, 0, 1)
                for item in after_factors
            )
            print("Balance-factor check:", "PASS" if valid_factors else "FAIL")
            print("Resulting AVL root:", avl_root.data if avl_root else "None")

        bst_valid = check_bst(bst_root)
        avl_valid, _ = check_avl(avl_root)

        expected_values = sorted(set(values))

        inorder_valid = (
            bst_inorder(bst_root) == expected_values
            and avl_inorder(avl_root) == expected_values
        )

        root_valid = (
            expected_root is None
            or (avl_root is not None
                and avl_root.data == expected_root)
        )

        passed = (
            bst_valid and avl_valid
            and inorder_valid and root_valid
        )

        results.append({
            "name": name,
            "nodes": len(set(values)),
            "bst_height": bst_height(bst_root),
            "avl_height": height(avl_root),
            "passed": passed
        })

        print(f"{name:<22} {'PASS' if passed else 'FAIL'}")

    total_passed = sum(item["passed"] for item in results)

    print("\n---------------------------------------")
    print(f"Total: {total_passed}/{len(results)} test cases passed")

    return results


# ==========================================
# # The results table presents node counts, tree heights, and each test's pass/fail status.
# 6. RESULTS TABLE
# ==========================================

# Formats the saved test results into aligned terminal columns.
def display_results(results):
    print("\n========== RESULTS TABLE ==========")

    print(f"{'Test Case':<22}{'Nodes':>8}"
          f"{'BST H':>9}{'AVL H':>9}{'Result':>10}")

    print("-" * 58)

    for item in results:
        status = "PASS" if item["passed"] else "FAIL"

        print(f"{item['name']:<22}{item['nodes']:>8}"
              f"{item['bst_height']:>9}{item['avl_height']:>9}"
              f"{status:>10}")

    print("-" * 58)

    passed = sum(item["passed"] for item in results)
    print(f"Test Cases Passed: {passed}/{len(results)}")


# ==========================================
# # Matplotlib is imported inside this function so the rest of the program can run without it.
# 7. GRAPH GENERATION
# ==========================================

# Draws paired bars to compare BST and AVL heights for each test case.
def create_graph(results):
    try:
        import matplotlib.pyplot as plt

        names = [item["name"] for item in results]
        bst_heights = [item["bst_height"] for item in results]
        avl_heights = [item["avl_height"] for item in results]

        positions = list(range(len(names)))
        width = 0.35

        plt.figure(figsize=(12, 6))

        plt.bar(
            [p - width / 2 for p in positions],
            bst_heights,
            width,
            label="Ordinary BST"
        )

        plt.bar(
            [p + width / 2 for p in positions],
            avl_heights,
            width,
            label="AVL Tree"
        )

        plt.xlabel("Test Cases")
        plt.ylabel("Tree Height")
        plt.title("BST vs AVL Height Across All Test Cases")
        plt.xticks(positions, names, rotation=35, ha="right")
        plt.legend()
        plt.tight_layout()

        plt.savefig("height_comparison.png", dpi=300)
        plt.close()

        print("\nGraph saved successfully as height_comparison.png")

    except ImportError:
        print("\nMatplotlib is not installed.")
        print("Install it using: pip install matplotlib")


# ==========================================
# # The same value is searched in both trees so their comparison counts can be compared.
# 8. SEARCH COMPARISON
# ==========================================

def search_comparison(bst_root, avl_root, value):
    bst_found, bst_count = bst_search(bst_root, value)
    avl_found, avl_count = avl_search(avl_root, value)

    print("\n========== SEARCH COMPARISON ==========")

    print("Search Value:", value)
    print("BST:", "Found" if bst_found else "Not Found")
    print("BST Comparisons:", bst_count)

    print("AVL:", "Found" if avl_found else "Not Found")
    print("AVL Comparisons:", avl_count)


# ==========================================
# # Sorted input highlights how an ordinary BST can become skewed while AVL rebalances.
# 9. RUNTIME COMPARISON
# ==========================================

# Measures insertion time for increasing sorted input sizes in both tree types.
def runtime_comparison():
    print("\n========== RUNTIME COMPARISON ==========")

    print(f"{'Input Size':<15}{'BST Time (ms)':>20}"
          f"{'AVL Time (ms)':>20}")

    for size in [100, 300, 600]:
        values = list(range(1, size + 1))

        start = time.perf_counter()

        bst_root = None
        for value in values:
            bst_root, _ = insert_bst(bst_root, value)

        bst_time = (time.perf_counter() - start) * 1000

        start = time.perf_counter()

        avl_root = None
        for value in values:
            avl_root, _, _ = insert_avl(avl_root, value)

        avl_time = (time.perf_counter() - start) * 1000

        print(f"{size:<15}{bst_time:>20.4f}{avl_time:>20.4f}")


# ==========================================
# # This estimates the shallow size of one node object and its attribute dictionary.
# 10. MEMORY COMPARISON
# ==========================================

# Compares approximate memory used by one BST node and one AVL node.
def memory_comparison():
    bst_node = BSTNode(1)
    avl_node = AVLNode(1)

    bst_size = (sys.getsizeof(bst_node)
                + sys.getsizeof(bst_node.__dict__))

    avl_size = (sys.getsizeof(avl_node)
                + sys.getsizeof(avl_node.__dict__))

    print("\n========== MEMORY COMPARISON ==========")

    print("Approximate BST Node Size:", bst_size, "bytes")
    print("Approximate AVL Node Size:", avl_size, "bytes")

    print("\nBST Node Storage: O(n)")
    print("AVL Node Storage: O(n)")
    print("AVL stores additional height information.")
    print("These are shallow object estimates, not total memory usage.")


# ==========================================
# # This section prints the expected operation costs and the input rules used by the program.
# 11. COMPLEXITY AND ASSUMPTIONS
# ==========================================

# Prints the complexity summary and the assumptions used by this implementation.
def display_analysis():
    print("\n========== COMPLEXITY ANALYSIS ==========")

    print(f"{'Operation':<22}{'BST':<20}{'AVL'}")
    print("-" * 55)

    print(f"{'Search':<22}{'Average O(log n)':<20}{'O(log n)'}")
    print(f"{'Insertion':<22}{'Average O(log n)':<20}{'O(log n)'}")
    print(f"{'Worst Case':<22}{'O(n)':<20}{'O(log n)'}")
    print(f"{'Rotation':<22}{'Not applicable':<20}{'O(1)'}")
    print(f"{'Node Storage':<22}{'O(n)':<20}{'O(n)'}")

    print("\nASSUMPTIONS AND INPUT HANDLING")

    print("1. Only integer values are accepted.")
    print("2. Duplicate values are ignored.")
    print("3. Empty trees are allowed.")
    print("4. Height is measured in number of nodes.")
    print("5. Empty tree height is zero.")
    print("6. Balance Factor = Left Height - Right Height.")
    print("7. Valid AVL balance factors are -1, 0 and +1.")
    print("8. Runtime depends on the computer and Python environment.")
    print("9. Invalid non-integer inputs are rejected.")


# ==========================================
# # The main function stores both tree roots and controls the interactive menu.
# 12. MAIN MENU
# ==========================================

# Runs the menu and keeps the current BST, AVL tree, and latest test results.
def main():
    bst_root = None
    avl_root = None
    results = None

    print("\n========================================")
    print("          AVL TREE MAINTENANCE ")
    print("         BST AND AVL COMPARISON")
    print("========================================")

    while True:
        print("\n--------------- MENU ---------------")
        print("1. Insert elements")
        print("2. Display BST and AVL Trees")
        print("3. Search for an element")
        print("4. Run all 10 test cases")
        print("5. Display results table and save graph")
        print("6. Runtime and memory comparison")
        print("7. Complexity and assumptions")
        print("8. Exit")
        print("------------------------------------")

        try:
            choice = int(input("Enter your choice: "))

        except ValueError:
            print("Invalid input. Enter a number from 1 to 8.")
            continue

        if choice == 1:
            try:
                values = list(map(
                    int,
                    input("Enter elements separated by spaces: ").split()
                ))

                if not values:
                    print("No elements entered.")
                    continue

                for value in values:
                    bst_root, _ = insert_bst(bst_root, value)

                    avl_root, rotation, inserted = insert_avl(
                        avl_root, value
                    )

                    if not inserted:
                        print(f"\n{value}: Duplicate ignored.")
                    else:
                        message = (
                            rotation if rotation != "None"
                            else "No rotation"
                        )

                        print(f"\nInserted {value}: {message}")
                        print("Balance Factors:",
                              ", ".join(display_balance(avl_root)))

                results = None

            except ValueError:
                print("Invalid input. Please enter integers only.")

        elif choice == 2:
            display_trees(bst_root, avl_root)

        elif choice == 3:
            if bst_root is None:
                print("Tree is empty. Insert elements first.")
                continue

            try:
                value = int(input("Enter value to search: "))
                search_comparison(bst_root, avl_root, value)

            except ValueError:
                print("Invalid input. Enter an integer.")

        elif choice == 4:
            results = run_tests()

        elif choice == 5:
            if results is None:
                print("Run the test cases first using option 4.")
            else:
                display_results(results)
                create_graph(results)

        elif choice == 6:
            runtime_comparison()
            memory_comparison()

        elif choice == 7:
            display_analysis()

        elif choice == 8:
            print("\nProgram completed. Thank you!")
            break

        else:
            print("Invalid choice. Select an option from 1 to 8.")


if __name__ == "__main__":
    main()
