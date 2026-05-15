from django.db import models
from django.db.models import Avg

def apply_heuristics(student, current_evaluation):
    """
    Applies heuristic rules to determine a more accurate risk level.
    """
    score = current_evaluation.score
    answers = current_evaluation.answers.all()
    
    # 1. High Impact Rule: If any critical symptom (sleep, rest, fatigue) is 5, it's a major risk
    high_symptoms = answers.filter(
        models.Q(question__category='sintoma', value=5) |
        models.Q(question__text__icontains='sueño', value__gte=4) |
        models.Q(question__text__icontains='descanso', value__gte=4)
    ).count()
    
    # 2. Coping Buffer Rule: If coping strategies are high, reduce effective stress
    coping_score = answers.filter(question__category='estrategia').aggregate(Avg('value'))['value__avg'] or 0
    
    # 3. Trend Rule: Compare with previous evaluation
    previous_eval = student.evaluations.exclude(id=current_evaluation.id).order_by('-date').first()
    trend_up = False
    if previous_eval:
        if current_evaluation.score > previous_eval.score + 10:
            trend_up = True

    # Final Heuristic Level Determination
    final_level = "Leve"
    if score < 33:
        final_level = "Leve"
    elif score < 66:
        final_level = "Moderado"
    else:
        final_level = "Profundo"

    # Escalation Heuristics
    if high_symptoms >= 2:
        final_level = "Profundo"
    elif high_symptoms == 1 and final_level == "Leve":
        final_level = "Moderado"
        
    # Mitigation Heuristic
    if coping_score >= 4 and final_level == "Profundo":
        final_level = "Moderado" # Coping helps manage deep stress
        
    # Trend Escalation
    if trend_up and final_level == "Moderado":
        final_level = "Profundo (Tendencia Ascendente)"

    return final_level
