from django.db import models

class Medicine(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    uses = models.TextField()
    side_effects = models.TextField()
    dosage = models.CharField(max_length=100)
    interactions = models.TextField()

    def __str__(self):
        return self.name

class MedicalCondition(models.Model):
    name = models.CharField(max_length=100)
    symptoms = models.TextField()
    treatment = models.TextField()

    def __str__(self):
        return self.name

