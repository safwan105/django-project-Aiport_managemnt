import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Airport, AirportRoute
from django.shortcuts import render, redirect

@csrf_exempt
def add_route(request):
    """Add a new route (node) to the tree.
    
    """
    if request.method == "POST":
        data = json.loads(request.body)
        # Create parent airport if not already present
        parent, _ = Airport.objects.get_or_create(code=data['parent'])
        # Create child airport if not already present
        child, _ = Airport.objects.get_or_create(code=data['child'])
        # Create the route
        if AirportRoute.objects.filter(parent=parent, position=data['position']).exists():
            return JsonResponse({
                'success': False,
                'error': 'This position already exists for parent airport'
            })

        route = AirportRoute.objects.create(
            parent=parent,
            child=child,
            position=data['position'],
            duration=data['duration']
        )

        return JsonResponse({
            'success': True,
            'route': {
                'parent': parent.code,
                'child': child.code,
                'position': route.position,
                'duration': route.duration
            }
        })

def update_route(request, route_id):
    """
    Update an existing airport route.

    Allows updating:
    - position (LEFT / RIGHT)
    - duration

    Prevents:
    - Duplicate LEFT/RIGHT under the same parent
    """
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid request method'})

    try:
        route = AirportRoute.objects.get(id=route_id)

        duration = request.POST.get('duration')
        position = request.POST.get('position')

        # Validate inputs
        if not duration or not position:
            return JsonResponse({
                'success': False,
                'error': 'Missing duration or position'
            })

        # Prevent duplicate LEFT / RIGHT under same parent
        if AirportRoute.objects.filter(
            parent=route.parent,
            position=position
        ).exclude(id=route.id).exists():
            return JsonResponse({
                'success': False,
                'error': 'This position is already occupied for the parent airport'
            })

        route.duration = int(duration)
        route.position = position
        route.save()

        return JsonResponse({'success': True})

    except AirportRoute.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Route not found'})

def delete_route(request, route_id):
    """
    Delete an airport route.

    Rules:
    - A route cannot be deleted if its child airport
      has further child connections (tree integrity).
    """
    if request.method != "POST":
        return JsonResponse({'success': False, 'error': 'Invalid request method'})

    try:
        route = AirportRoute.objects.get(id=route_id)

        # Prevent deleting if child has further children
        if AirportRoute.objects.filter(parent=route.child).exists():
            return JsonResponse({
                'success': False,
                'error': 'Cannot delete. Child airport has further connections.'
            })

        route.delete()
        return JsonResponse({'success': True})

    except AirportRoute.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Route not found'})


def find_nth_node(request):
    """
    Find the Nth LEFT or RIGHT airport from a starting airport.
    Renders result in a separate page.
    """
    result = None

    if request.GET:
        start_code = request.GET.get('start')
        direction = request.GET.get('direction')
        n = request.GET.get('n')

        try:
            n = int(n)
            current = Airport.objects.get(code=start_code)

            for _ in range(n):
                route = AirportRoute.objects.filter(
                    parent=current,
                    position=direction
                ).first()

                if not route:
                    result = "No such route exists"
                    break

                current = route.child
            else:
                result = current.code

        except Airport.DoesNotExist:
            result = "Start airport not found"
        except ValueError:
            result = "Invalid N value"

    return render(request, 'routes/nth_node.html', {
        'result': result
    })



def longest_route(request):
    route = AirportRoute.objects.order_by('-duration').first()

    return render(request, 'routes/longest_route.html', {
        'route': route
    })


def shortest_path(request):
    result = None

    if request.GET:
        src = request.GET.get('source')
        dest = request.GET.get('destination')

        try:
            src_airport = Airport.objects.get(code=src)
            dest_airport = Airport.objects.get(code=dest)

            parent_map = {}
            for r in AirportRoute.objects.all():
                parent_map[r.child_id] = (r.parent_id, r.duration)

            def path_to_root(airport):
                path = []
                while airport.id in parent_map:
                    parent_id, dur = parent_map[airport.id]
                    path.append((airport.id, dur))
                    airport = Airport.objects.get(id=parent_id)
                return path

            path_src = path_to_root(src_airport)
            path_dest = path_to_root(dest_airport)

            src_nodes = {p[0] for p in path_src}

            lca = None
            for node_id, _ in path_dest:
                if node_id in src_nodes:
                    lca = node_id
                    break

            def dist_to_lca(path):
                total = 0
                for pid, d in path:
                    if pid == lca:
                        break
                    total += d
                return total

            total_distance = dist_to_lca(path_src) + dist_to_lca(path_dest)
            result = f"Shortest Duration = {total_distance}"

        except Airport.DoesNotExist:
            result = "Airport not found"

    return render(request, 'routes/shortest_path.html', {
        'routes': AirportRoute.objects.all(),
        'shortest_result': result
    })


def route_list(request):
    """
    Display all airport routes and provide airport list
    for autocomplete fields.
    """
    routes = AirportRoute.objects.select_related('parent', 'child')

    # Collect unique airport codes (parent + child)
    airports = Airport.objects.values_list('code', flat=True).distinct()

    return render(request, 'routes/route_list.html', {
        'routes': routes,
        'airports': airports
    })

