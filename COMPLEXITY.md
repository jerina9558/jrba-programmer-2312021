# Algorithm Complexity Analysis

| Function | Time Complexity | Space Complexity | One-line reason |
| --- | --- | --- | --- |
| `binary_search` | O(log n) | O(1) | Halves the search range on every step using only fixed index variables. |
| `merge_sort` | O(n log n) | O(n) | Splits the list across log n levels and allocates new lists of size n while merging. |
| `find_duplicates` | O(n + d log d) | O(n) | Scans the input once using sets, then sorts the d unique duplicate IDs. |
| `top_k_heaviest` | O(n log n) | O(n) | Sorts all n parcel tuples by (-weight, id) before slicing the top k IDs. |
| `shortest_route` | O((V + E) log V) | O(V + E) | Runs Dijkstra over V towns and E roads with heapq priority-queue operations and distance/previous dicts. |
