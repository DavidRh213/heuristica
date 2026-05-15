from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student, Question, Evaluation, Answer

class StudentAdmin(UserAdmin):
    model = Student
    list_display = ['matricula', 'email', 'first_name', 'last_name', 'is_staff']
    ordering = ('matricula',)
    fieldsets = (
        (None, {'fields': ('matricula', 'password')}),
        ('Información Personal', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas Importantes', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('matricula', 'first_name', 'last_name', 'email', 'password'),
        }),
    )
    search_fields = ('matricula', 'first_name', 'last_name', 'email')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            return qs.filter(is_staff=False, is_superuser=False)
        return qs # Superusers can still see everyone in the Django Admin

admin.site.register(Student, StudentAdmin)
admin.site.register(Question)
admin.site.register(Evaluation)
admin.site.register(Answer)
