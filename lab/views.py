import json
import secrets
from pathlib import Path

from django.conf import settings
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_safe

from . import jobs
from .audio import MAX_BYTES, MODEL, demo_wave


@require_safe
@ensure_csrf_cookie
def home(request):
    # Establish ownership before the JavaScript creates a comparison job.
    request.session.setdefault("lab_owner", secrets.token_urlsafe(24))
    return render(request, "lab/compare.html")


@require_safe
def demo_audio(request, clip):
    if clip not in {"a", "b"}:
        raise Http404
    return HttpResponse(demo_wave(clip), content_type="audio/wav")


def calibration():
    if not settings.LAB_CALIBRATION_REPORT:
        return None
    try:
        report = json.loads(Path(settings.LAB_CALIBRATION_REPORT).read_text(encoding="utf-8"))
        threshold = float(report["threshold"])
        holdout = report["holdout"]
        if report["model"] == MODEL and -1 <= threshold <= 1 and holdout["same_pairs"] > 0 and holdout["different_pairs"] > 0:
            return {"threshold": threshold, "holdout": holdout}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


@require_POST
@never_cache
def enqueue(request):
    owner = request.session.get("lab_owner")
    if owner is None:
        return JsonResponse({"error": "Reload the page and start the comparison again."}, status=400)
    if request.POST.get("mode") == "demo":
        left, right = demo_wave("a"), demo_wave("b")
    else:
        if request.POST.get("consent") != "confirmed":
            return JsonResponse({"error": "Confirm permission to use both recordings."}, status=400)
        uploads = [request.FILES.get(key) for key in ("a", "b")]
        if any(upload is None or upload.size > MAX_BYTES for upload in uploads):
            return JsonResponse({"error": "Choose two PCM WAV files no larger than 4 MiB each."}, status=400)
        left, right = (upload.read(MAX_BYTES + 1) for upload in uploads)
    job_id = jobs.enqueue(owner, left, right)
    if job_id is None:
        return JsonResponse({"error": "The analysis queue is full. Try again shortly."}, status=503)
    return JsonResponse({"url": reverse("result", args=[job_id])}, status=202)


@require_safe
@never_cache
def result(request, job_id):
    value = jobs.status(request.session.get("lab_owner"), job_id)
    if value is None:
        raise Http404
    if value["state"] == "ready":
        value["report"] = dict(value["report"], calibration=calibration())
    return JsonResponse(value)
