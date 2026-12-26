from math import hypot

from drawing import recording, rectangle, stroke_outline


NEIGHBORS = [
    (-1, 0), (-1, 1), (0, 1), (1, 1),
    (1, 0), (1, -1), (0, -1), (-1, -1),
]


def thin_bitmap(pixels):
    pixels = {point for point, ink in pixels.items() if ink}
    changed = True
    while changed:
        changed = False
        for phase in (0, 1):
            remove = []
            for x, y in pixels:
                neighbors = [
                    (x + dx, y + dy) in pixels
                    for dx, dy in [(0, -1), (1, -1), (1, 0), (1, 1),
                                   (0, 1), (-1, 1), (-1, 0), (-1, -1)]
                ]
                count = sum(neighbors)
                transitions = sum(
                    not neighbors[index] and neighbors[(index + 1) % 8]
                    for index in range(8)
                )
                if not 2 <= count <= 6 or transitions != 1:
                    continue
                p2, p3, p4, p5, p6, p7, p8, p9 = neighbors
                if phase == 0:
                    if p2 * p4 * p6 or p4 * p6 * p8:
                        continue
                elif p2 * p4 * p8 or p2 * p6 * p8:
                    continue
                remove.append((x, y))
            if remove:
                pixels.difference_update(remove)
                changed = True
    return pixels


def graph_for(pixels):
    graph = {point: set() for point in pixels}
    for x, y in pixels:
        for dx, dy in NEIGHBORS:
            neighbor = (x + dx, y + dy)
            if neighbor not in pixels:
                continue
            if dx and dy and ((x + dx, y) in pixels or (x, y + dy) in pixels):
                continue
            graph[(x, y)].add(neighbor)
    return graph


def components(pixels):
    remaining = set(pixels)
    result = []
    while remaining:
        seed = remaining.pop()
        component = {seed}
        stack = [seed]
        while stack:
            x, y = stack.pop()
            for dx, dy in NEIGHBORS:
                neighbor = (x + dx, y + dy)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        result.append(component)
    return result


def trace_paths(graph):
    visited = set()
    paths = []

    def edge(a, b):
        return tuple(sorted((a, b)))

    def walk(start, following):
        path = [start, following]
        visited.add(edge(start, following))
        previous, current = start, following
        while len(graph[current]) == 2:
            next_point = next(point for point in graph[current] if point != previous)
            if edge(current, next_point) in visited:
                break
            visited.add(edge(current, next_point))
            path.append(next_point)
            previous, current = current, next_point
        return path

    for node in sorted(graph):
        if len(graph[node]) == 2:
            continue
        for neighbor in sorted(graph[node]):
            if edge(node, neighbor) not in visited:
                paths.append(walk(node, neighbor))
    for node in sorted(graph):
        for neighbor in sorted(graph[node]):
            if edge(node, neighbor) not in visited:
                paths.append(walk(node, neighbor))
    paths.extend([[node] for node, neighbors in graph.items() if not neighbors])
    return paths


def point_distance(point, start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = hypot(dx, dy)
    if not length:
        return hypot(point[0] - start[0], point[1] - start[1])
    return abs(dy * point[0] - dx * point[1] + end[0] * start[1] - end[1] * start[0]) / length


def simplify_open(points, tolerance=0.38):
    if len(points) <= 2:
        return points
    start, end = points[0], points[-1]
    index, distance = max(
        enumerate(points[1:-1], start=1),
        key=lambda item: point_distance(item[1], start, end),
    )
    if point_distance(points[index], start, end) <= tolerance:
        return [start, end]
    left = simplify_open(points[:index + 1], tolerance)
    right = simplify_open(points[index:], tolerance)
    return left[:-1] + right


def simplify_path(points, closed):
    if len(points) < 4:
        return points
    if not closed:
        return simplify_open(points)
    first = min(range(len(points)), key=lambda index: points[index][0])
    second = max(range(len(points)), key=lambda index: points[index][0])
    if first > second:
        first, second = second, first
    if first == second:
        return points
    rotated = points[first:] + points[:first]
    split = second - first
    arc1 = rotated[:split + 1]
    arc2 = rotated[split:] + [rotated[0]]
    result = simplify_open(arc1)[:-1] + simplify_open(arc2)[:-1]
    return result if len(result) >= 3 else points


def quadratic_samples(points, closed, steps=5):
    if len(points) <= 2:
        return points
    result = []
    if closed:
        count = len(points)
        start = (
            (points[0][0] + points[1][0]) / 2,
            (points[0][1] + points[1][1]) / 2,
        )
        result.append(start)
        for index in range(count):
            control = points[index]
            following = points[(index + 1) % count]
            end = ((control[0] + following[0]) / 2, (control[1] + following[1]) / 2)
            origin = result[-1]
            for step in range(1, steps + 1):
                t = step / steps
                result.append((
                    (1 - t) ** 2 * origin[0] + 2 * (1 - t) * t * control[0] + t ** 2 * end[0],
                    (1 - t) ** 2 * origin[1] + 2 * (1 - t) * t * control[1] + t ** 2 * end[1],
                ))
    else:
        result.append(points[0])
        for index in range(1, len(points) - 1):
            control = points[index]
            following = points[index + 1]
            end = ((control[0] + following[0]) / 2, (control[1] + following[1]) / 2)
            origin = result[-1]
            for step in range(1, steps + 1):
                t = step / steps
                result.append((
                    (1 - t) ** 2 * origin[0] + 2 * (1 - t) * t * control[0] + t ** 2 * end[0],
                    (1 - t) ** 2 * origin[1] + 2 * (1 - t) * t * control[1] + t ** 2 * end[1],
                ))
        result.append(points[-1])
    return result


def has_sharp_corner(points):
    if len(points) < 3:
        return False
    for index in range(1, len(points) - 1):
        before = points[index - 1]
        current = points[index]
        following = points[index + 1]
        x1, y1 = current[0] - before[0], current[1] - before[1]
        x2, y2 = following[0] - current[0], following[1] - current[1]
        length1, length2 = hypot(x1, y1), hypot(x2, y2)
        if not length1 or not length2:
            continue
        cosine = (x1 * x2 + y1 * y2) / (length1 * length2)
        if cosine < 0.42:
            return True
    return False


def centerline_bitmap(rows):
    pixels = {
        (column, row): bool(bits & (1 << (11 - column)))
        for row, bits in enumerate(rows)
        for column in range(12)
    }
    small_components = []
    for component in components({point for point, ink in pixels.items() if ink}):
        width = max(point[0] for point in component) - min(point[0] for point in component) + 1
        height = max(point[1] for point in component) - min(point[1] for point in component) + 1
        if len(component) <= 16 and width <= 4 and height <= 4:
            small_components.append(component)
    small_pixels = set().union(*small_components) if small_components else set()
    skeleton = thin_bitmap({point: ink for point, ink in pixels.items() if point not in small_pixels})
    paths = trace_paths(graph_for(skeleton))
    output = recording()
    for component in small_components:
        cx = (sum(point[0] for point in component) / len(component) + 0.5) * 50
        cy = 800 - (sum(point[1] for point in component) / len(component) + 0.5) * 50
        width = max(point[0] for point in component) - min(point[0] for point in component) + 1
        height = max(point[1] for point in component) - min(point[1] for point in component) + 1
        dot_width = max(64, width * 30)
        dot_height = max(64, height * 30)
        rectangle(
            output,
            cx - dot_width / 2,
            cy - dot_height / 2,
            cx + dot_width / 2,
            cy + dot_height / 2,
        )
    for path in paths:
        closed = len(path) > 3 and path[0] == path[-1]
        if closed:
            path = path[:-1]
        path = simplify_path(path, closed)
        if closed or not has_sharp_corner(path):
            path = quadratic_samples(path, closed)
        points = [
            ((column + 0.5) * 50, 800 - (row + 0.5) * 50)
            for column, row in path
        ]
        stroke_outline(output, points, 72, closed=closed)
    return output
