from django.shortcuts import redirect, render
from django.views import View
from django.http import HttpResponse, JsonResponse
from application.models import Scan, AcousticAnalysis, Sample, Questionaire
from application.forms import EnrollForm, QuestionairForm
from application.tasks import returnmsg, initiate_identification, clone_audio
from application.acoustic_analysis import init_acoustic
from django.contrib import messages


class Home(View):
    template_name = "landing.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name,)


class Enroll(View):
    template_name = "enroll.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name,)

    def post(self, request, *args, **kwargs):
        form = EnrollForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.save()
            data = Sample.objects.get(pk=data.pk)
            clone_audio(data)
            response = JsonResponse({})
            response["HX-Redirect"] = f"/identification/{data.id}"

            return response
        else:
            return HttpResponse(returnmsg(1, form.errors.as_text()))


class Identify(View):
    template_name = "identify.html"

    def get(self, request, id, *args, **kwargs):
        if Sample.objects.filter(id=id).exists():
            sample = Sample.objects.get(id=id)
            id_proc, similarity = initiate_identification(sample)
            if id_proc is not None:
                calculated_similarity = int(((float(similarity) / 1) * 100))
                scan = Scan.objects.create(
                    name=id_proc.name, sample=id_proc, identified=True, similarity=calculated_similarity)
            response = redirect("results", id=scan.pk)
            return response
        return render(request, self.template_name,)


class Results(View):
    template_name = "results.html"

    def get(self, request, id, *args, **kwargs):
        if Scan.objects.filter(pk=id).exists():
            scan = Scan.objects.get(pk=id)
            context = {
                "name": scan.sample.name,
                "identified": scan.identified,
                "human_sample": scan.sample.sample.url,
                "cloned_sample": scan.sample.cloned_sample.url,
                "similarity": scan.similarity,
                "id": scan.id,
            }
            return render(request, self.template_name, context=context)
        else:
            return redirect("home")

    def post(self, request, id, *args, **kwargs):
        if Scan.objects.filter(pk=id).exists():
            scan = Scan.objects.get(pk=id)
            form = QuestionairForm(request.POST)
            if form.is_valid():
                Questionaire.objects.create(is_accurate=form.cleaned_data.get("is_accurate"), accuracy_percentage=form.cleaned_data.get(
                    "accuracy"), what_do_you_think=form.cleaned_data.get("wdyt"), scan=scan)
                messages.success(request, "Successfully saved questionaire")
            context = {
                "name": scan.sample.name,
                "human_sample": scan.sample.sample.url,
                "cloned_sample": scan.sample.cloned_sample.url,
                "similarity": scan.similarity,
                "id": scan.id,
            }

            return render(request, self.template_name, context=context)
        else:
            return redirect("home")


class AcousticAnalysisView(View):
    template_name = "acoustic.html"

    def get(self, request, id, *args, **kwargs):
        if Scan.objects.filter(id=id).exists():
            scan = Scan.objects.get(id=id)
            if AcousticAnalysis.objects.filter(scan=scan).exists():
                analysis = AcousticAnalysis.objects.get(scan=scan)
                context = {
                    "id": analysis.id,
                    "analysis": analysis.results,
                }
            else:
                wav_file = scan.sample.cloned_sample.path
                analysis_result = init_acoustic(wav_file)
                db_object = AcousticAnalysis.objects.create(
                    scan=scan, results=analysis_result)
                context = {
                    "id": db_object.id,
                    "analysis": db_object.results,
                }
            return render(request, self.template_name, context)
        else:
            return redirect("home")
