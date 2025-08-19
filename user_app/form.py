from django import forms

from user_app.models import UserModel, Video


class studentForm(forms.ModelForm):
    class Meta:
        model= UserModel
        fields = ['trainer']
        widgets = {

            'trainer': forms.Select(attrs={'class': 'form-control', 'placeholder': 'Enter the trainer name:'}),


        }

class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['video_name', 'video']
        widgets = {
            'video_name': forms.TextInput(attrs={'class': 'form-control'}),
        }