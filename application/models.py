from django.db import models
from django.core.validators import FileExtensionValidator
import uuid


class Sample(models.Model):
    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    name = models.CharField(max_length=150)
    sample = models.FileField(upload_to="samples/",
                              validators=[FileExtensionValidator(allowed_extensions=["wav", "mp3"])])
    date_added = models.DateTimeField(auto_now_add=True)
    cloned_sample = models.FileField(
        upload_to="cloned/", validators=[FileExtensionValidator(allowed_extensions=["wav", "mp3"])], blank=True, null=True)

    class Meta:
        ordering = ["-date_added"]

    def __str__(self):
        return self.name


class Scan(models.Model):
    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    name = models.CharField(max_length=200, blank=True, null=True)
    sample = models.ForeignKey(
        Sample, on_delete=models.CASCADE, blank=True, null=True)
    similarity = models.CharField(max_length=150, null=True, blank=True)
    identified = models.BooleanField(default=False)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        ordering = ["-date_added"]


class AcousticAnalysis(models.Model):
    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    scan = models.OneToOneField(Scan, on_delete=models.CASCADE)
    results = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_added"]

    def __str__(self):
        return f"{self.scan.sample.name}"


class Questionaire(models.Model):
    what_do_you_think = models.CharField(max_length=150, blank=True)
    accuracy_percentage = models.CharField(max_length=10, blank=True)
    is_accurate = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)
    scan = models.ForeignKey(Scan, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return f"Questionaire for {self.scan.sample.name}"

    class Meta:
        ordering = ["-date"]
