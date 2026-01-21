from django.urls import path
from .views  import add_route, route_list,find_nth_node,longest_route,shortest_path,delete_route,update_route

urlpatterns = [
    path('', route_list, name='route_list'),
    path('add-route/', add_route, name='add_route'),
    path('find-nth/', find_nth_node, name='find_nth_node'),
    path('longest/', longest_route, name='longest_route'),
    path('shortest/', shortest_path, name='shortest_path'),
    path('delete-route/<int:route_id>/', delete_route, name='delete_route'),
    path('update-route/<int:route_id>/', update_route, name='update_route'),

]
