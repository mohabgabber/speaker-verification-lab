from django.urls import path
from application.views import Home, Enroll, Identify, Results, AcousticAnalysisView
urlpatterns = [
    path('', Home.as_view(), name='home'),
    path('enrollment/', Enroll.as_view(), name='enroll'),
    path('identification/<str:id>', Identify.as_view(), name='identify'),
    path('results/<str:id>/', Results.as_view(), name="results"),
    path('acoustic/<str:id>', AcousticAnalysisView.as_view(), name="acoustic"),
]
