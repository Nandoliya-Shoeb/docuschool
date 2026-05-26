from django.db import models
from django.contrib.auth.models import User

class ReportTemplate(models.Model):
    ORIENTATION_CHOICES = [
        ('auto', 'ઓટો (Auto)'),
        ('portrait', 'પોર્ટ્રેટ (Portrait)'),
        ('landscape', 'લેન્ડસ્કેપ (Landscape)'),
    ]

    name = models.CharField('ટેમ્પ્લેટનું નામ', max_length=200)
    selected_columns = models.JSONField('પસંદ કરેલી કૉલમ્સ')
    column_order = models.JSONField('કૉલમ ક્રમ')
    orientation = models.CharField('પેજ ઓરિએન્ટેશન', max_length=20, choices=ORIENTATION_CHOICES, default='auto')
    
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='report_templates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name
