import re
from django import forms
from .models import Usuario, Rol

class RegistroForm(forms.ModelForm):
    contrasena = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'pattern': '^[a-zA-Z0-9]+$'}),
        min_length=8,
        help_text="Mínimo 8 caracteres, solo letras y números permitidos."
    )
    nombre = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'pattern': r'^[a-zA-Z\s]+$'}),
        help_text="Solo letras y espacios."
    )
    correo = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'correo']

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if not re.match(r'^[a-zA-Z\s]+$', nombre):
            raise forms.ValidationError("El nombre contiene caracteres inválidos.")
        return nombre

    def clean_contrasena(self):
        contrasena = self.cleaned_data.get('contrasena')
        if not re.match(r'^[a-zA-Z0-9]+$', contrasena):
            raise forms.ValidationError("La contraseña solo puede contener letras y números, sin caracteres especiales.")
        return contrasena

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['contrasena'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    correo = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    contrasena = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'pattern': '^[a-zA-Z0-9]+$'}),
    )

    def clean_contrasena(self):
        contrasena = self.cleaned_data.get('contrasena')
        if not re.match(r'^[a-zA-Z0-9]+$', contrasena):
            raise forms.ValidationError("La contraseña contiene caracteres no permitidos.")
        return contrasena

class UsuarioAdminForm(forms.ModelForm):
    contrasena = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'pattern': '^[a-zA-Z0-9]+$'}),
        min_length=8,
        required=False,
        help_text="Déjalo en blanco para mantener la contraseña actual."
    )
    nombre = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'pattern': r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$'}),
        help_text="Solo letras y espacios."
    )
    correo = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    id_rol = forms.ModelChoiceField(
        queryset=Rol.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Rol"
    )
    verificado = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Verificado"
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'correo', 'id_rol', 'verificado']

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre')
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$', nombre):
            raise forms.ValidationError("El nombre contiene caracteres inválidos.")
        return nombre

    def clean_contrasena(self):
        contrasena = self.cleaned_data.get('contrasena')
        if contrasena and not re.match(r'^[a-zA-Z0-9]+$', contrasena):
            raise forms.ValidationError("La contraseña solo puede contener letras y números, sin caracteres especiales.")
        return contrasena

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get('contrasena'):
            user.set_password(self.cleaned_data['contrasena'])
        if commit:
            user.save()
        return user

