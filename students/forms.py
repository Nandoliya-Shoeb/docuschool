from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        exclude = ['teacher', 'created_at', 'updated_at', 'sr_no']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'school_entry_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        
        # Override field labels dynamically from SchoolSettings
        try:
            from settings_app.utils import get_or_create_school_settings
            settings = get_or_create_school_settings(self.teacher) if self.teacher else None
            if settings:
                # Standard fields label overrides
                if 'roll_no' in self.fields:
                    self.fields['roll_no'].label = settings.roll_no_label
                if 'gr_no' in self.fields:
                    self.fields['gr_no'].label = settings.gr_no_label
                if 'name' in self.fields:
                    self.fields['name'].label = settings.name_label
                if 'village' in self.fields:
                    self.fields['village'].label = settings.village_label
                if 'mobile' in self.fields:
                    self.fields['mobile'].label = settings.mobile_label
                if 'birth_date' in self.fields:
                    self.fields['birth_date'].label = settings.birth_date_label
                if 'school_entry_date' in self.fields:
                    self.fields['school_entry_date'].label = settings.school_entry_date_label
                if 'marks' in self.fields:
                    self.fields['marks'].label = settings.marks_label
                if 'gender' in self.fields:
                    self.fields['gender'].label = settings.gender_label
                
                # Custom columns extra_1 to extra_10 label overrides
                for i in range(1, 21):
                    field_name = f'extra_{i}'
                    label_attr = f'extra_{i}_label'
                    if field_name in self.fields:
                        self.fields[field_name].label = getattr(settings, label_attr, self.fields[field_name].label)
        except Exception:
            pass

        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-input gu-input'})

    def clean(self):
        cleaned_data = super().clean()
        from .import_utils import clean_cell_value

        for field_name, value in list(cleaned_data.items()):
            if isinstance(value, str):
                cleaned_data[field_name] = clean_cell_value(value)

        roll_no = cleaned_data.get('roll_no')
        if roll_no and self.teacher:
            qs = Student.objects.filter(teacher=self.teacher, roll_no=roll_no)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('roll_no', 'આ ક્રમ નં. તમારી યાદીમાં પહેલેથી છે.')
        return cleaned_data
