from django.db import models
from django.contrib.auth.models import User

class Sport(models.Model):
    name = models.CharField(max_length=100)
    api_id = models.CharField(max_length=50, unique=True) # ID from external API

    def __str__(self):
        return self.name

class Team(models.Model):
    name = models.CharField(max_length=100)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE)
    api_id = models.CharField(max_length=50, unique=True)
    logo_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    favorite_teams = models.ManyToManyField(Team, blank=True)
    favorite_sports = models.ManyToManyField(Sport, blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
