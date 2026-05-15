from django.shortcuts import render, redirect
import json
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Student, Question, Evaluation, Answer
from .forms import StudentRegistrationForm, EvaluationForm
from .heuristics import apply_heuristics
from django.core.mail import send_mail
from django.conf import settings

def register_view(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenido {user.first_name}, tu cuenta ha sido creada.")
            return redirect('dashboard')
    else:
        form = StudentRegistrationForm()
    return render(request, 'evaluations/register.html', {'form': form})

@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_report')
        
    evaluations = request.user.evaluations.all().order_by('-date')
    general_avg = request.user.get_general_average()
    
    # Prepare data for Chart.js
    recent_evals = list(evaluations[:10])
    chart_labels = json.dumps([e.date.strftime('%d/%m') for e in reversed(recent_evals)])
    chart_scores = json.dumps([e.score for e in reversed(recent_evals)])
    
    return render(request, 'evaluations/dashboard.html', {
        'evaluations': evaluations,
        'general_avg': general_avg,
        'chart_labels': chart_labels,
        'chart_scores': chart_scores
    })

@login_required
def take_evaluation(request):
    if request.user.is_staff:
        return redirect('admin_report')
        
    questions = Question.objects.all().order_by('category', 'order')
    if request.method == 'POST':
        form = EvaluationForm(request.POST, questions=questions)
        if form.is_valid():
            total_points = 0
            max_points = len(questions) * 5
            
            evaluation = Evaluation.objects.create(student=request.user)
            
            for q in questions:
                val = int(form.cleaned_data[f'question_{q.id}'])
                Answer.objects.create(evaluation=evaluation, question=q, value=val)
                total_points += val
            
            # Calculate percentage score
            score_percentage = (total_points / max_points) * 100
            evaluation.score = round(score_percentage, 2)
            
            # Apply Heuristics
            evaluation.heuristic_level = apply_heuristics(request.user, evaluation)
            evaluation.save()
            
            messages.success(request, f"Evaluación completada. Nivel Heurístico: {evaluation.heuristic_level}")
            
            # Send email alert if stress is high (based on heuristics)
            if "Profundo" in evaluation.heuristic_level:
                send_alert_email(request.user, evaluation)
                
            return redirect('dashboard')
    else:
        form = EvaluationForm(questions=questions)
    
    return render(request, 'evaluations/evaluation.html', {'form': form, 'questions': questions})

def send_alert_email(user, evaluation):
    subject = f"⚠️ Alerta de Bienestar Académico - {user.first_name}"
    general_avg = user.get_general_average()
    
    html_message = f"""
    <div style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 600px; margin: auto; border: 1px solid #e2e8f0; border-radius: 15px; overflow: hidden; background-color: #ffffff;">
        <div style="background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%); padding: 30px; text-align: center;">
            <h1 style="color: #ffffff; margin: 0; font-size: 24px;">Atención a tu Bienestar</h1>
        </div>
        <div style="padding: 40px; color: #1e293b; line-height: 1.6;">
            <p style="font-size: 18px;">Hola <strong>{user.first_name}</strong>,</p>
            <p>Hemos analizado tu historial académico y tu última evaluación de estrés mediante nuestro motor de inteligencia heurística.</p>
            
            <div style="display: flex; gap: 20px; margin: 30px 0;">
                <div style="flex: 1; background-color: #fff1f2; border-left: 4px solid #e11d48; padding: 15px; border-radius: 8px;">
                    <p style="margin: 0; color: #9f1239; font-weight: bold; font-size: 14px;">Última Evaluación:</p>
                    <p style="margin: 5px 0 0 0; font-size: 18px; color: #e11d48; font-weight: bold;">{evaluation.score}%</p>
                    <p style="margin: 0; font-size: 12px; color: #be123c;">{evaluation.heuristic_level}</p>
                </div>
                <div style="flex: 1; background-color: #f0f9ff; border-left: 4px solid #0ea5e9; padding: 15px; border-radius: 8px;">
                    <p style="margin: 0; color: #0369a1; font-weight: bold; font-size: 14px;">Promedio General:</p>
                    <p style="margin: 5px 0 0 0; font-size: 18px; color: #0284c7; font-weight: bold;">{general_avg}%</p>
                    <p style="margin: 0; font-size: 12px; color: #0369a1;">Estado Histórico</p>
                </div>
            </div>
            
            <p>Detectamos que tu nivel de riesgo actual es <strong>{evaluation.heuristic_level}</strong>. Este nivel indica que la carga académica o factores personales están impactando significativamente tu desempeño.</p>
            
            <p>Te recomendamos tomar las siguientes acciones:</p>
            <ul style="color: #475569;">
                <li>Acercarte al departamento de orientación estudiantil.</li>
                <li>Tomar breves descansos entre tus sesiones de estudio.</li>
                <li>Priorizar tus horas de sueño y descanso físico.</li>
            </ul>
            
            <div style="text-align: center; margin-top: 40px;">
                <a href="http://127.0.0.1:8000/dashboard/" style="background: #6366f1; color: white; padding: 12px 25px; text-decoration: none; border-radius: 10px; font-weight: bold; display: inline-block;">Ver mi Dashboard</a>
            </div>
        </div>
        <div style="background-color: #f8fafc; padding: 20px; text-align: center; color: #94a3b8; font-size: 12px; border-top: 1px solid #e2e8f0;">
            <p style="margin: 0;">Este es un mensaje automático del Sistema SPEAE.</p>
            <p style="margin: 5px 0 0 0;">© 2026 Sistema Predictivo de Estrés Académico</p>
        </div>
    </div>
    """
    
    try:
        send_mail(
            subject,
            "", # Plain text fallback
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=True,
            html_message=html_message
        )
    except:
        pass

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

def admin_report(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    
    students = Student.objects.filter(is_staff=False, is_superuser=False)
    # Sort students by their general average stress
    students_with_avg = []
    for s in students:
        avg = s.get_general_average()
        last_eval = s.evaluations.order_by('-date').first()
        risk = last_eval.heuristic_level if last_eval else "N/A"
        students_with_avg.append({
            'student': s,
            'avg': avg,
            'risk': risk
        })
    
    students_with_avg.sort(key=lambda x: x['avg'], reverse=True)
    
    return render(request, 'evaluations/admin_report.html', {'students': students_with_avg})
@login_required
def manual_alert(request, student_id):
    if not request.user.is_staff:
        return redirect('dashboard')
        
    student = Student.objects.get(id=student_id)
    last_eval = student.evaluations.order_by('-date').first()
    
    if last_eval:
        send_alert_email(student, last_eval)
        messages.success(request, f"Alerta enviada correctamente a {student.first_name}.")
    else:
        messages.error(request, f"El estudiante {student.first_name} no tiene evaluaciones aún.")
        
    return redirect('admin_report')
@login_required
def evaluation_detail(request, eval_id):
    evaluation = Evaluation.objects.get(id=eval_id)
    # Security check: Students can only see their own evaluations
    if not request.user.is_staff and evaluation.student != request.user:
        return redirect('dashboard')
        
    answers = evaluation.answers.all().select_related('question')
    return render(request, 'evaluations/evaluation_detail.html', {
        'evaluation': evaluation,
        'answers': answers
    })
