from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db.models import Avg

class StudentManager(BaseUserManager):
    def create_user(self, matricula, password=None, **extra_fields):
        if not matricula:
            raise ValueError('La matrícula es obligatoria')
        user = self.model(matricula=matricula, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, matricula, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(matricula, password, **extra_fields)

class Student(AbstractUser):
    username = None
    matricula = models.CharField(max_length=20, unique=True, verbose_name="Matrícula")
    
    USERNAME_FIELD = 'matricula'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'email']
    
    objects = StudentManager()
    
    def get_general_average(self):
        avg = self.evaluations.aggregate(Avg('score'))['score__avg']
        return round(avg, 2) if avg else 0

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.matricula})"

class Question(models.Model):
    CATEGORY_CHOICES = [
        ('estresor', 'Estresor (Situación)'),
        ('sintoma', 'Síntoma (Reacción)'),
        ('estrategia', 'Estrategia de Afrontamiento'),
    ]
    text = models.CharField(max_length=500)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    order = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.category}: {self.text[:50]}..."

class Evaluation(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='evaluations')
    date = models.DateTimeField(auto_now_add=True)
    score = models.FloatField(default=0)
    level = models.CharField(max_length=50, blank=True) # Basic level
    heuristic_level = models.CharField(max_length=50, blank=True) # Level based on heuristics

    def calculate_basic_level(self):
        if self.score < 33:
            return "Leve"
        elif self.score < 66:
            return "Moderado"
        else:
            return "Profundo"

    def save(self, *args, **kwargs):
        self.level = self.calculate_basic_level()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Evaluación de {self.student.matricula} - {self.date.strftime('%Y-%m-%d')}"

class Answer(models.Model):
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    value = models.IntegerField() # 1-5 scale

    def __str__(self):
        return f"{self.evaluation.id} - Q{self.question.id}: {self.value}"
