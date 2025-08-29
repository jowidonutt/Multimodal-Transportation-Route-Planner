import heapq
from datetime import datetime
from data import village_graph

# Traffic zones and traffic time ranges
traffic_zones = {'KVNHS', 'KVES', 'CDM', 'CHURCH'}
traffic_time_ranges = [("11:00", "13:00"), ("17:30", "19:00")]

# Convert time string to 24-hour format
def convert_time_to_24hr(time_str):
    return datetime.strptime(time_str, "%I:%M%p").strftime("%H:%M")

# Check if the current time is within the traffic time range
def is_traffic_time(current_time):
    for start, end in traffic_time_ranges:
        if start <= current_time <= end:
            return True
    return False

# Dijkstra's Algorithm
def dijkstra(graph, start, end, mode, current_time):
    pq = [(0, start, [])]
    distances = {node: float('inf') for node in graph}
    distances[start] = 0

    is_traffic = is_traffic_time(current_time)  # Check if the inputted time is in the traffic times

    visited = set()

    traffic_applied = False  # Flag to apply traffic delay only once

    # Check if the destination is reachable with the selected mode
    if all(mode not in weights for _, weights in graph.get(end, [])):
        return float('inf'), [], False, False  # Not reachable by this mode

    while pq:
        current_distance, current_node, path = heapq.heappop(pq)

        if current_node in visited:
            continue
        visited.add(current_node)

        if current_node == end:
            return current_distance, path + [current_node], True, True

        for neighbor, weights in graph.get(current_node, []):
            if mode not in weights:
                continue

            travel_time = weights[mode]

            # Apply traffic delay only once
            if is_traffic and not traffic_applied and current_node in traffic_zones:
                if mode == 'bus':
                    travel_time += 7  # For bus, 7 minutes delay lang
                elif mode == 'biking':
                    travel_time += 3  # For Bike, 3 minutes kasi pwede sumingit
                traffic_applied = True  # Set flag to prevent applying delay again

            new_distance = current_distance + travel_time

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                heapq.heappush(pq, (new_distance, neighbor, path + [current_node]))

    return float('inf'), [], False, True  # No route found but mode is valid

# User Input
while True:
    print("\n------------------------------ Transportation Route Planner ------------------------------")
    print("The Format for Location is: (Landmark or PHASE-STREET-POINT A/B)(e.g., Primark, 1A-Apple-A, 1B-Apple-B)")
    start = input("\nEnter starting location: ").strip().upper()
    if start not in map(str.upper, village_graph.keys()):
        print("\nInvalid location. Please try again.")
        continue

    end = input("Enter destination: ").strip().upper()
    if end not in map(str.upper, village_graph.keys()):
        print("\nInvalid location. Please try again.")
        continue

    mode = input("Choose transportation mode (walking/biking/bus): ").strip().lower()
    if mode not in {'walking', 'biking', 'bus'}:
        print("Invalid mode. Please choose walking, biking, or bus.")
        continue

    time = input("Enter current time (e.g., 7:00AM): ").strip()
    try:
        current_time = convert_time_to_24hr(time)
    except ValueError:
        print("\nInvalid time format. Please use the format hh:mmAM/PM.")
        continue

    # Normalize graph keys
    normalized_graph = {key.upper(): value for key, value in village_graph.items()}

    # Run Dijkstra's algorithm
    distance, route, reachable, mode_supported = dijkstra(normalized_graph, start, end, mode, current_time)

    if not mode_supported:
        print(f"\nThe destination {end} isn't accessible by {mode}. Try using walking or biking.")
    elif distance == float('inf'):
        print("\nNo route found.")
    elif mode == 'bus' and not reachable:
        print(f"\nDestination {end} is not accessible by bus. Closest stop is {route[-1]}. Consider walking or biking.")
    else:
        print(f"\nTotal travel time: {distance} minutes")
        print("Route:", " -> ".join(route))

    # For Looping
    another = input("\nDo you want to plan another route? (yes/no): ").strip().lower()
    if another != 'yes':
        break
