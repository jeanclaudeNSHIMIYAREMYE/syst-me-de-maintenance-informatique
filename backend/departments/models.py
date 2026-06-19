
#departments/models.py
from django.db import models
from django.core.validators import MinLengthValidator

# Create your models here.
class Department(models.Model):
    
    """Modèle représentant un département/service de l'entreprise"""
    
    name = models.CharField(max_length=100, unique=True, validators=[MinLengthValidator(2)], help_text="Nom du département (ex: Informatique, RH, Finance)")
    code = models.CharField(max_length=10, unique=True, validators=[MinLengthValidator(2)], help_text="Code unique du département (ex: IT, HR, FIN)")
    description = models.TextField(blank=True,null=True, help_text="Description du département (optionnel)")
    manager = models.ForeignKey("users.User", verbose_name="Responsable", on_delete=models.SET_NULL, blank=True, null=True, related_name="managed_departments", help_text="Nom du responsable du département (optionnel)")
    parent_department = models.ForeignKey("self", verbose_name="Département parent", on_delete=models.SET_NULL, blank=True, null=True, related_name="sub_departments", help_text="Département parent (optionnel)")
    is_active = models.BooleanField(default=True, help_text="Indique si le département est actif ou non")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Date de création du département")
    updated_at = models.DateTimeField(auto_now=True, help_text="Date de dernière mise à jour du département")
    
    
    class Meta:
        verbose_name = "Département"
        verbose_name_plural = "Départements"
        ordering = ["name"]
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['is_active']),
            ]
        
    
    def __str__(self):
        return self.name
    def get_employees_count(self):
        """Retourne le nombre d'employés dans ce département"""
        return self.user_set.filter(is_active=True).count()
    def get_equipements_count(self):
        """Retourne le nombre d'équipements associés à ce département"""
        return self.equipment_set.filter(is_active=True).count()