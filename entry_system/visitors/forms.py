from django import forms
from .models import Visitor, CarCheck
from .models import OfficerMovement, Officer
from django.utils import timezone

class VisitorForm(forms.ModelForm):
    class Meta:
        model = Visitor
        fields = [
            "name",
            "register",
            "phone",
            "purpose",
            "officer_info",
        ]
        widgets = {
            "officer_info": forms.HiddenInput()
        }





class CarCheckForm(forms.ModelForm):
    class Meta:
        model = CarCheck
        fields = [
            'km_in',
            'km_out',
            'note',
        ]


class OfficerMovementForm(forms.ModelForm):
    officer = forms.ModelChoiceField(
        queryset=Officer.objects.all(),
        widget=forms.HiddenInput(),
        required=True
    )

    class Meta:
        model = OfficerMovement
        fields = [
            'officer', 'purpose', 'date', 'time_out', 'time_in'
        ]