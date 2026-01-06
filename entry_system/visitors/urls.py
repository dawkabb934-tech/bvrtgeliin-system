from django.urls import path
from . import views

urlpatterns = [

    # ======================
    # AUTH
    # ======================
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('home/', views.home, name='home'),

    # ======================
    # VISITORS
    # ======================
    path('', views.list_visitors, name='list_visitors'),
    path('add/', views.add_visitor, name='add_visitor'),
    path('<int:id>/', views.visitor_detail, name='visitor_detail'),
    path('<int:id>/edit/', views.edit_visitor, name='edit_visitor'),
    path('<int:id>/delete/', views.delete_visitor, name='delete_visitor'),

    # ======================
    # DAILY NOTE
    # ======================
    path(
        'daily-note/<str:module>/<str:date>/',
        views.daily_note_create,
        name='daily_note_create'
    ),
    path(
        'daily-note/<str:module>/<str:date>/edit/',
        views.daily_note_edit,
        name='daily_note_edit'
    ),

    # ======================
    # OFFICER MOVEMENT
    # ======================
    path(
        'officer-movement/',
        views.officer_movement_list,
        name='officer_movement_list'
    ),
    path(
        'officer-movement/add/',
        views.officer_movement_add,
        name='officer_movement_add'
    ),
    path(
        'officer-movement/<int:pk>/',
        views.officer_movement_detail,
        name='officer_movement_detail'
    ),
    path(
        'officer/edit/<int:id>/',
        views.officer_movement_edit,
        name='officer_movement_edit'
    ),
    path(
        'officer/delete/<int:id>/',
        views.officer_movement_delete,
        name='officer_movement_delete'
    ),

    # ======================
    # CAR CHECK
    # ======================
    path('car-check/', views.car_check_list, name='car_check_list'),
    path('car-check/add/', views.car_check_add, name='car_check_add'),
    path('car-check/<int:pk>/', views.car_check_detail, name='car_check_detail'),
    path('car-check/<int:pk>/edit/', views.car_check_edit, name='car_check_edit'),
    path('car-check/<int:pk>/delete/', views.car_check_delete, name='car_check_delete'),

    # ======================
    # API (AUTOCOMPLETE)
    # ======================
    path('api/marks/', views.mark_autocomplete, name='mark_autocomplete'),
    path('api/last-km/', views.last_km_api, name='last_km_api'),
    path('api/officers/', views.officer_autocomplete, name='officer_autocomplete'),
]
