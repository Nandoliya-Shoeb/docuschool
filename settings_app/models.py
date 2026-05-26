from django.db import models
from django.contrib.auth.models import User


class SchoolSettings(models.Model):
    teacher = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='school_settings',
        verbose_name='શિક્ષક',
    )
    school_name = models.CharField('શાળાનું નામ', max_length=255, default='શાળાનું નામ')
    academic_year = models.CharField('શૈક્ષણિક વર્ષ', max_length=20, default='2024-25')
    teacher_name = models.CharField('શિક્ષકનું નામ', max_length=200, blank=True, null=True)
    class_name = models.CharField('ધોરણ / વર્ગ', max_length=100, blank=True, null=True)
    
    # Standard Column Label Overrides
    roll_no_label = models.CharField('ક્રમ નં. નું નામ', max_length=50, default='ક્રમ નં.')
    gr_no_label = models.CharField('જી.આર. નં. નું નામ', max_length=50, default='જી.આર. નં.')
    name_label = models.CharField('વિદ્યાર્થીનું નામ નું નામ', max_length=50, default='વિદ્યાર્થીનું નામ')
    village_label = models.CharField('ગામ નું નામ', max_length=50, default='ગામ')
    mobile_label = models.CharField('મોબાઇલ નું નામ', max_length=50, default='મોબાઇલ')
    birth_date_label = models.CharField('જન્મ તારીખ નું નામ', max_length=50, default='જન્મ તારીખ')
    school_entry_date_label = models.CharField('શાળા પ્રવેશ તારીખ નું નામ', max_length=50, default='શાળા પ્રવેશ તારીખ')
    marks_label = models.CharField('ગુણ નું નામ', max_length=50, default='ગુણ')
    gender_label = models.CharField('જાતિ નું નામ', max_length=50, default='જાતિ')
    
    # Custom Field Labels
    extra_1_label = models.CharField('વધારાની કોલમ ૧ નું નામ', max_length=50, default='SR.NO')
    extra_2_label = models.CharField('વધારાની કોલમ ૨ નું નામ', max_length=50, default='વધારાની માહિતી ૨')
    extra_3_label = models.CharField('વધારાની કોલમ ૩ નું નામ', max_length=50, default='વધારાની માહિતી ૩')
    extra_4_label = models.CharField('વધારાની કોલમ ૪ નું નામ', max_length=50, default='વધારાની માહિતી ૪')
    extra_5_label = models.CharField('વધારાની કોલમ ૫ નું નામ', max_length=50, default='વધારાની માહિતી ૫')
    extra_6_label = models.CharField('વધારાની કોલમ ૬ નું નામ', max_length=50, default='વધારાની માહિતી ૬')
    extra_7_label = models.CharField('વધારાની કોલમ ૭ નું નામ', max_length=50, default='વધારાની માહિતી ૭')
    extra_8_label = models.CharField('વધારાની કોલમ ૮ નું નામ', max_length=50, default='વધારાની માહિતી ૮')
    extra_9_label = models.CharField('વધારાની કોલમ ૯ નું નામ', max_length=50, default='વધારાની માહિતી ૯')
    extra_10_label = models.CharField('વધારાની કોલમ ૧૦ નું નામ', max_length=50, default='વધારાની માહિતી ૧૦')
    extra_11_label = models.CharField('વધારાની કોલમ ૧૧ નું નામ', max_length=50, default='વધારાની માહિતી ૧૧')
    extra_12_label = models.CharField('વધારાની કોલમ ૧૨ નું નામ', max_length=50, default='વધારાની માહિતી ૧૨')
    extra_13_label = models.CharField('વધારાની કોલમ ૧૩ નું નામ', max_length=50, default='વધારાની માહિતી ૧૩')
    extra_14_label = models.CharField('વધારાની કોલમ ૧૪ નું નામ', max_length=50, default='વધારાની માહિતી ૧૪')
    extra_15_label = models.CharField('વધારાની કોલમ ૧૫ નું નામ', max_length=50, default='વધારાની માહિતી ૧૫')
    extra_16_label = models.CharField('વધારાની કોલમ ૧૬ નું નામ', max_length=50, default='વધારાની માહિતી ૧૬')
    extra_17_label = models.CharField('વધારાની કોલમ ૧૭ નું નામ', max_length=50, default='વધારાની માહિતી ૧૭')
    extra_18_label = models.CharField('વધારાની કોલમ ૧૮ નું નામ', max_length=50, default='વધારાની માહિતી ૧૮')
    extra_19_label = models.CharField('વધારાની કોલમ ૧૯ નું નામ', max_length=50, default='વધારાની માહિતી ૧૯')
    extra_20_label = models.CharField('વધારાની કોલમ ૨૦ નું નામ', max_length=50, default='વધારાની માહિતી ૨૦')

    class Meta:
        verbose_name = 'શાળા સેટિંગ'
        verbose_name_plural = 'શાળા સેટિંગ્સ'

    def __str__(self):
        return f'{self.school_name} ({self.teacher.username})'
