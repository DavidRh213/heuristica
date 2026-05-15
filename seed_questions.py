import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stress_prediction.settings')
django.setup()

from evaluations.models import Question

# Clear old questions
Question.objects.all().delete()

questions = [
    # Carga Académica (Tareas, Proyectos, Exámenes)
    ('La cantidad de tareas diarias que dejan los profesores', 'estresor'),
    ('La complejidad de los proyectos finales de las materias', 'estresor'),
    ('La presión de tener varios exámenes en una misma semana', 'estresor'),
    ('El tiempo que dedico a estudiar fuera del horario de clases', 'estresor'),
    ('La preocupación por obtener una calificación baja en un examen importante', 'estresor'),
    ('La dificultad para entender los temas antes de una entrega de proyecto', 'estresor'),
    
    # Salud y Sentimientos (Sueño, Descanso, Emociones)
    ('Me cuesta conciliar el sueño pensando en las tareas pendientes', 'sintoma'),
    ('Siento que no descanso lo suficiente incluso después de dormir', 'sintoma'),
    ('Me siento irritable o de mal humor por la carga de estudio', 'sintoma'),
    ('Siento fatiga o cansancio físico constante durante el semestre', 'sintoma'),
    ('Me siento abrumado por la cantidad de proyectos que debo entregar', 'sintoma'),
    ('Siento que no tengo tiempo para descansar o realizar actividades de ocio', 'sintoma'),
    ('He sentido ganas de llorar o desesperación por la presión escolar', 'sintoma'),
    
    # Afrontamiento (Cómo se maneja)
    ('Intento dormir al menos 7 horas para rendir mejor en los exámenes', 'estrategia'),
    ('Divido mis proyectos grandes en tareas pequeñas para no estresarme', 'estrategia'),
    ('Tomo descansos cortos entre mis horas de estudio', 'estrategia'),
    ('Hablo con mis amigos sobre cómo nos sentimos con las tareas', 'estrategia'),
    ('Busco ayuda con tutores o compañeros cuando un proyecto es muy difícil', 'estrategia'),
]

for text, cat in questions:
    Question.objects.get_or_create(text=text, category=cat)

print("Preguntas detalladas sobre tareas, exámenes y salud sembradas correctamente.")
