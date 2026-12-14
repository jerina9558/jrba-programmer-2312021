"""Core search, sort, duplicate detection, and shortest-route algorithms."""

import heapq


# AI-assisted (Gemini), checked by me.
def binary_search(sorted_items, target):
    """Return the index of target in sorted_items, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        current = sorted_items[mid]
        if current == target:
            return mid
        if current < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


# AI-assisted (Gemini), checked by me.
def _merge(left, right, key_func):
    """Merge two sorted lists stably using key_func."""
    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # Use <= so equal keys keep the item from the left half first (stable).
        if key_func(left[i]) <= key_func(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# AI-assisted (Gemini), checked by me.
def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item), preserving stability."""
    if len(items) <= 1:
        return list(items)

    key_func = (lambda item: item) if key is None else key
    mid = len(items) // 2
    left_sorted = merge_sort(items[:mid], key=key_func)
    right_sorted = merge_sort(items[mid:], key=key_func)
    return _merge(left_sorted, right_sorted, key_func)


# AI-assisted (Gemini), checked by me.
def find_duplicates(ids):
    """Return sorted list of IDs that appear more than once in O(n) time."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    return sorted(duplicates)


# AI-assisted (Gemini), checked by me.
def top_k_heaviest(parcels, k):
    """Return IDs of the k heaviest parcels, breaking weight ties by smaller ID."""
    if k <= 0:
        return []

    ordered = sorted(parcels, key=lambda pair: (-pair[1], pair[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


# AI-assisted (Gemini), checked by me.
def build_graph(rows):
    """Build an undirected weighted adjacency dict from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


# AI-assisted (Gemini), checked by me.
def shortest_route(graph, start, end):
    """Find shortest (total_km, path) from start to end using Dijkstra with heapq."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    heap = [(0, start)]
    distances = {start: 0}
    previous = {}
    visited = set()

    while heap:
        current_dist, current_town = heapq.heappop(heap)
        if current_town in visited:
            continue
        visited.add(current_town)

        if current_town == end:
            path = []
            node = end
            while node is not None:
                path.append(node)
                node = previous.get(node)
            path.reverse()
            return (current_dist, path)

        for neighbour, distance in graph[current_town].items():
            if neighbour in visited:
                continue
            new_dist = current_dist + distance
            if new_dist < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_dist
                previous[neighbour] = current_town
                heapq.heappush(heap, (new_dist, neighbour))

    return (None, [])
