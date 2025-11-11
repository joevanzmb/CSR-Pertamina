from django.urls import path, include
from . import views

app_name = 'core'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('kegiatan/', views.list_kegiatan_view, name='list_kegiatan'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('docmanager/', views.docmanager_view, name='docmanager'),
    path('docmanager/delete/<str:item_type>/<int:pk>/', views.delete_document_view, name='delete_document'),
    path('eval-outcome/', views.evaluasi_outcome_view, name='eval_outcome'),
    path('save-evaluasi/', views.save_evaluasi_view, name='save_evaluasi'),
    path('delete-evaluasi/<int:pk>/', views.delete_evaluasi_view, name='delete_evaluasi'),
    path('manage-user/', views.manage_user_view, name='manage_user'),
    path('export-data/', views.export_data_view, name='export_data'),
    # Mengelompokkan URL untuk ekspor data PDF
    path("export/pdf/", views.export_pdf, name="export_pdf"),
    path("export/categories/", views.categories_json, name="export_categories"),

    path('kegiatan/<int:pk>/detail/', views.get_kegiatan_detail_json, name='get_kegiatan_detail'),
    path('kegiatan/<int:pk>/edit/', views.edit_kegiatan_view, name='edit_kegiatan'),
    path('kegiatan/<int:pk>/approve/', views.approve_kegiatan_view, name='approve_kegiatan'), # URL BARU
    path('kegiatan/<int:pk>/update-status/', views.update_kegiatan_status_view, name='update_kegiatan_status'),
    path('kegiatan/<int:pk>/delete/', views.delete_kegiatan_view, name='delete_kegiatan'),
]