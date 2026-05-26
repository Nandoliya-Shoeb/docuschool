from django.db import models
from django.contrib.auth.models import User
from reports.gujarati_labels import GENDER_CHOICES

class Student(models.Model):
    roll_no = models.IntegerField('ક્રમ નં.')
    gr_no = models.CharField('જી.આર. નં.', max_length=50, blank=True, null=True)
    sr_no = models.CharField('એસ.આર. નં.', max_length=50, blank=True, null=True)
    name = models.CharField('વિદ્યાર્થીનું નામ', max_length=200)
    village = models.CharField('ગામ', max_length=100, blank=True, null=True)
    mobile = models.CharField('મોબાઇલ', max_length=20, blank=True, null=True)
    birth_date = models.DateField('જન્મ તારીખ', blank=True, null=True)
    school_entry_date = models.DateField('શાળા પ્રવેશ તારીખ', blank=True, null=True)
    marks = models.CharField('ગુણ', max_length=50, blank=True, null=True)
    gender = models.CharField('જાતિ', max_length=50, blank=True, null=True)
    
    # Custom Extra Fields
    extra_1 = models.CharField('વધારાની માહિતી ૧', max_length=200, blank=True, null=True)
    extra_2 = models.CharField('વધારાની માહિતી ૨', max_length=200, blank=True, null=True)
    extra_3 = models.CharField('વધારાની માહિતી ૩', max_length=200, blank=True, null=True)
    extra_4 = models.CharField('વધારાની માહિતી ૪', max_length=200, blank=True, null=True)
    extra_5 = models.CharField('વધારાની માહિતી ૫', max_length=200, blank=True, null=True)
    extra_6 = models.CharField('વધારાની માહિતી ૬', max_length=200, blank=True, null=True)
    extra_7 = models.CharField('વધારાની માહિતી ૭', max_length=200, blank=True, null=True)
    extra_8 = models.CharField('વધારાની માહિતી ૮', max_length=200, blank=True, null=True)
    extra_9 = models.CharField('વધારાની માહિતી ૯', max_length=200, blank=True, null=True)
    extra_10 = models.CharField('વધારાની માહિતી ૧૦', max_length=200, blank=True, null=True)
    extra_11 = models.CharField('વધારાની માહિતી ૧૧', max_length=200, blank=True, null=True)
    extra_12 = models.CharField('વધારાની માહિતી ૧૨', max_length=200, blank=True, null=True)
    extra_13 = models.CharField('વધારાની માહિતી ૧૩', max_length=200, blank=True, null=True)
    extra_14 = models.CharField('વધારાની માહિતી ૧૪', max_length=200, blank=True, null=True)
    extra_15 = models.CharField('વધારાની માહિતી ૧૫', max_length=200, blank=True, null=True)
    extra_16 = models.CharField('વધારાની માહિતી ૧૬', max_length=200, blank=True, null=True)
    extra_17 = models.CharField('વધારાની માહિતી ૧૭', max_length=200, blank=True, null=True)
    extra_18 = models.CharField('વધારાની માહિતી ૧૮', max_length=200, blank=True, null=True)
    extra_19 = models.CharField('વધારાની માહિતી ૧૯', max_length=200, blank=True, null=True)
    extra_20 = models.CharField('વધારાની માહિતી ૨૦', max_length=200, blank=True, null=True)

    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='students')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_no']
        unique_together = [['teacher', 'roll_no']]

    def __str__(self):
        return f"{self.roll_no} - {self.name}"
