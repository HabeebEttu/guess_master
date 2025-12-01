from django import forms

class GameGuessForm(forms.Form):
    guess = forms.IntegerField(
        label='Your Guess',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your guess',
            'autofocus': True
        })
    )

