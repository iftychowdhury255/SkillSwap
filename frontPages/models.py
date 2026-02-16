from django.db import models


class HeroSection(models.Model):
    description = models.TextField()
    image = models.ImageField(upload_to="hero/")
    button1_text = models.CharField(max_length=50)
    button1_link = models.URLField()
    button2_link = models.URLField(blank=True, null=True)
    button2_text = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return "Hero Section"


class Stat(models.Model):
    icon_class = models.CharField(max_length=50)  # Example: fas fa-users
    number = models.PositiveIntegerField()
    label = models.CharField(max_length=100)

    def __str__(self):
        return self.label


class Feature(models.Model):
    icon_class = models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.title


class Step(models.Model):
    icon_class = models.CharField(max_length=50)
    title = models.CharField(max_length=100)
    description = models.TextField()

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class CTA(models.Model):
    description = models.TextField()
    button_text = models.CharField(max_length=50)
    button_link = models.URLField()
    point_1 = models.CharField(max_length=100)
    point_2 = models.CharField(max_length=100)
    point_3 = models.CharField(max_length=100)

    def __str__(self):
        return "CTA Section"
