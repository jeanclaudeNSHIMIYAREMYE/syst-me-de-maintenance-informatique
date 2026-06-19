#users/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import EmailValidator, MinLengthValidator
from django.utils import timezone
from departments.models import Department

# Create your models here.

class UserRole(models.TextChoices):
    """Role des utilisateurs dans le styème de maintenance"""
    ADMIN = 'ADMIN', 'Administrateur'
    TECHNICIAN = 'TECH', 'Technicien'
    RESPONSIBLE = 'RESP', 'Responsable'
    MANAGER = 'MGR', 'Manager'
    USER = 'USER', 'Utilisateur'
class User(AbstractUser):
      """
    Modèle utilisateur étendu avec rôles et informations supplémentaires
    """
     # Champs obligatoires
      email = models.EmailField(unique=True,validators=[EmailValidator()],help_text="Adresse email unique de l'utilisateur"
    )
      username = models.CharField(max_length=150,unique=True,validators=[MinLengthValidator(3)],help_text="Nom d'utilisateur unique"
                                  
    )                          
    #informations personnelles
      first_name = models.CharField(max_length=30, blank=True, help_text="Prénom de l'utilisateur (optionnel)")
      last_name = models.CharField(max_length=30, blank=True, help_text="Nom de famille de l'utilisateur (optionnel)")
      phone= models.CharField(max_length=20, blank=True, help_text="Numéro de téléphone de l'utilisateur (optionnel)")
      profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True, help_text="Photo de profil de l'utilisateur (optionnel)")
      role = models.CharField(max_length=10, choices=UserRole.choices, default=UserRole.USER, help_text="Rôle de l'utilisateur dans le système")
      department = models.ForeignKey(Department, on_delete=models.SET_NULL, blank=True, null=True, related_name="users", help_text="Département auquel l'utilisateur appartient (optionnel)")
      
      
      #status et disponibilité
      is_active = models.BooleanField(default=True, help_text="Indique si l'utilisateur est actif ou non")
      is_available = models.BooleanField(default=True, help_text="Indique si l'utilisateur est disponible pour des tâches ou non")
      last_activity = models.DateTimeField(blank=True, null=True, help_text="Date et heure de la dernière activité de l'utilisateur")
      
      #date
      date_joined = models.DateTimeField(default=timezone.now, help_text="Date d'inscription de l'utilisateur")
      updated_at = models.DateTimeField(auto_now=True, help_text="Date de dernière mise à jour du profil de l'utilisateur")
      last_password_change = models.DateTimeField(null=True, blank=True)
      
       # Champs spécifiques aux techniciens
      skills = models.JSONField(default=list,blank=True,help_text="Compétences du technicien (ex: ['Réseau', 'Hardware', 'Software'])")
      max_concurrent_interventions = models.PositiveIntegerField( default=3,help_text="Nombre maximum d'interventions simultanées")
      
      
      USERNAME_FIELD = 'email'
      REQUIRED_FIELDS = ['username', 'first_name', 'last_name', 'role']
      
      class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['department']),
            models.Index(fields=['is_available']),
        ]
      def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
      def get_full_name(self):
        """Retourne le nom complet de l'utilisateur"""
        return f"{self.first_name} {self.last_name}".strip()
    
      def get_ongoing_interventions_count(self):
        """Nombre d'interventions en cours"""
        return self.assigned_interventions.filter(
            status__in=['ASS', 'INP']
        ).count()
      def can_accept_new_intervention(self):
        """Vérifie si le technicien peut accepter une nouvelle intervention"""
        return self.is_available and self.get_ongoing_interventions_count() < self.max_concurrent_interventions
    
      def has_permission(self, required_role):
        """Vérifie si l'utilisateur a un rôle suffisant"""
        roles_hierarchy = {
            'USER': 0,
            'TECH': 1,
            'RESP': 2,
            'MGR': 3,
            'ADMIN': 4
        }
        return roles_hierarchy.get(self.role, 0) >= roles_hierarchy.get(required_role, 0)
      def is_technician(self):
        return self.role in [UserRole.TECHNICIAN, UserRole.RESPONSIBLE, UserRole.ADMIN]