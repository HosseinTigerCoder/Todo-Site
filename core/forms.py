from django import forms
from .models import Task
from jalali_date.widgets import AdminJalaliDateWidget,AdminSplitJalaliDateTime
from jalali_date.fields import JalaliDateField,JalaliDateTimeField,SplitJalaliDateTimeField
from jalali_date import date2jalali
from django.utils import timezone
from datetime import datetime

class EditTaskForm(forms.ModelForm):
    reminder_date = JalaliDateField(label='تاریخ',widget=AdminJalaliDateWidget({'placeholder':date2jalali(timezone.now()).strftime('%Y/%m/%d')}))
    reminder_time = forms.TimeField(
        label='افزودن زمان یادآوری',
        required=False,
        widget=forms.TimeInput(attrs={
            'type': 'time',
            'class': 'form-input time-input',
            'step': '60'
        })
    )
    class Meta:
        model = Task
        exclude = ['user']
        labels = {
            'title':'عنوان',
            'status':'وضعیت',
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.reminder_date:
            reminder = timezone.localtime(self.instance.reminder_date)

        self.initial['reminder_time'] = reminder.time()

    def clean(self):
        self.cleaned_data = super().clean()
        reminder_date = self.cleaned_data.get('reminder_date')
        reminder_time = self.cleaned_data.get('reminder_time')
        if reminder_date and reminder_time:
            reminder_datetime = datetime.combine(reminder_date,reminder_time)
            self.cleaned_data['reminder_date'] = timezone.make_aware(reminder_datetime,timezone.get_current_timezone())
        else:
            self.cleaned_data['reminder_date'] = None
        return self.cleaned_data

class TaskForm(forms.ModelForm):

    title = forms.CharField(
        label='عنوان',
        widget=forms.TextInput({
            'placeholder': 'کار مورد نظر را وارد کنید'
        })
    )

    reminder_date = JalaliDateField(
        label='تاریخ یادآوری',
        widget=AdminJalaliDateWidget({
            'placeholder': date2jalali(timezone.now()).strftime('%Y/%m/%d')
        }),
        required=False
    )

    reminder_time = forms.TimeField(
        label='ساعت یادآوری',
        required=False,
        widget=forms.TimeInput(attrs={
            'type': 'time',
            'class': 'form-input time-input',
            'step': '60'
        })
    )

    class Meta:
        model = Task
        exclude = ['user', 'status']


    def clean(self):
        cleaned_data = super().clean()

        reminder_date = cleaned_data.get('reminder_date')
        reminder_time = cleaned_data.get('reminder_time')

        if reminder_date and reminder_time:
            reminder_datetime = datetime.combine(
                reminder_date,
                reminder_time
            )

            cleaned_data['reminder_date'] = timezone.make_aware(
                reminder_datetime,
                timezone.get_current_timezone()
            )

        elif reminder_date or reminder_time:
            raise forms.ValidationError(
                'برای یادآوری، هم تاریخ و هم ساعت را وارد کنید.'
            )

        else:
            cleaned_data['reminder_date'] = None

        return cleaned_data


    def save(self, commit=True):
        instance = super().save(commit=False)

        instance.reminder_date = self.cleaned_data['reminder_date']

        if commit:
            instance.save()

        return instance
