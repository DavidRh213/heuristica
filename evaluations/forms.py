from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Student, Answer

class StudentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, label="Nombre Completo")
    email = forms.EmailField(label="Correo Electrónico")
    matricula = forms.CharField(max_length=20, label="Matrícula")

    class Meta(UserCreationForm.Meta):
        model = Student
        fields = ('first_name', 'email', 'matricula')

class EvaluationForm(forms.Form):
    def __init__(self, *args, **kwargs):
        questions = kwargs.pop('questions')
        super(EvaluationForm, self).__init__(*args, **kwargs)
        for q in questions:
            self.fields[f'question_{q.id}'] = forms.ChoiceField(
                label=q.text,
                choices=[(i, str(i)) for i in range(1, 6)],
                widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                required=True
            )
