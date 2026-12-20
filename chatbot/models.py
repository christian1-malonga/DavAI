from django.db import models


class Medicine(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    aliases = models.CharField(max_length=200, blank=True, help_text="Other names and brands, comma-separated.")
    drug_class = models.CharField(max_length=80)
    prescription = models.BooleanField(default=False)
    uses = models.TextField()
    adult_dose = models.TextField()
    side_effects = models.TextField()
    warnings = models.TextField()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def alias_list(self) -> list[str]:
        return [a.strip() for a in self.aliases.split(",") if a.strip()]


class Interaction(models.Model):
    AVOID, CAUTION, OK = "avoid", "caution", "ok"
    LEVELS = [(AVOID, "Avoid combining"), (CAUTION, "Use with caution"), (OK, "Usually compatible")]

    first = models.ForeignKey(Medicine, related_name="+", on_delete=models.CASCADE)
    second = models.ForeignKey(Medicine, related_name="+", on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS)
    note = models.TextField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["first", "second"], name="unique_pair")]

    def __str__(self):
        return f"{self.first} + {self.second}: {self.get_level_display()}"

    @classmethod
    def between(cls, a: Medicine, b: Medicine):
        return cls.objects.filter(models.Q(first=a, second=b) | models.Q(first=b, second=a)).first()
