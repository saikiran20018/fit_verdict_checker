from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .utils import generate_fit_verdict


class HomeView(TemplateView):
    """Serves the single-page frontend."""

    template_name = "index.html"


class FitVerdictView(APIView):
    """
    POST /api/verdict/
    Body: {"resume_text": "...", "jd_text": "..."}
    Returns a verdict (Qualified / Almost There / Not Yet) plus three reasons.
    """

    def post(self, request):
        resume_text = (request.data.get("resume_text") or "").strip()
        jd_text = (request.data.get("jd_text") or "").strip()

        if not resume_text or not jd_text:
            return Response(
                {"error": "Both resume_text and jd_text are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = generate_fit_verdict(resume_text, jd_text)
        except Exception as exc:  # noqa: BLE001 - surface a clean error to the client
            return Response(
                {"error": f"Verdict generation failed: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(result, status=status.HTTP_200_OK)
