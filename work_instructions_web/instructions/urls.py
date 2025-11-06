"""URL Configuration for Work Instructions App"""
from django.urls import path
from . import views

app_name = 'instructions'

urlpatterns = [
    # Main page
    path('', views.index, name='index'),

    # API endpoints - General
    path('api/work-instruction/', views.get_work_instruction, name='get_work_instruction'),
    path('api/general-info/', views.save_general_info, name='save_general_info'),

    # API endpoints - Steps
    path('api/steps/', views.add_step, name='add_step'),
    path('api/steps/<int:step_index>/', views.update_step, name='update_step'),
    path('api/steps/<int:step_index>/delete/', views.delete_step, name='delete_step'),
    path('api/steps/reorder/', views.reorder_steps, name='reorder_steps'),

    # API endpoints - Images
    path('api/steps/<int:step_index>/image/', views.upload_step_image, name='upload_step_image'),
    path('api/steps/<int:step_index>/image/delete/', views.delete_step_image, name='delete_step_image'),
    path('api/steps/<int:step_index>/image/rotate/', views.rotate_step_image, name='rotate_step_image'),

    # API endpoints - Annotations
    path('api/steps/<int:step_index>/annotations/', views.save_step_annotations, name='save_step_annotations'),

    # API endpoints - Excel Generation
    path('api/generate/', views.generate_excel, name='generate_excel'),
]
