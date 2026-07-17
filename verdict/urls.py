from django.urls import path

from .views import FitVerdictView

urlpatterns = [
    path("verdict/", FitVerdictView.as_view(), name="fit-verdict"),
]
