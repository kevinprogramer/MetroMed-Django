from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.http import HttpResponse
import csv
from .models import Usuario, Rol
from .forms import RegistroForm, LoginForm
from functools import wraps

# Decorador personalizado para roles
def role_required(*role_names):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.id_rol and request.user.id_rol.nombre in role_names:
                return view_func(request, *args, **kwargs)
            messages.error(request, "No tienes permisos para acceder a esta área.")
            return redirect('home')
        return _wrapped_view
    return decorator

def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            correo = form.cleaned_data.get('correo')
            contrasena = form.cleaned_data.get('contrasena')
            user = authenticate(request, username=correo, password=contrasena)
            if user is not None:
                auth_login(request, user)
                messages.success(request, f"Bienvenido, {user.nombre}")
                return redirect('home')
            else:
                messages.error(request, "Credenciales incorrectas.")
    else:
        form = LoginForm()
        
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/login.html', {'form': form})
    return render(request, 'usuarios/login.html', {'form': form})

def user_logout(request):
    auth_logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('login')
def user_register(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # Asignar rol de usuario regular por defecto
            rol_regular = Rol.objects.filter(nombre='Usuario Regular').first()
            if rol_regular:
                user.id_rol = rol_regular
            user.save()
            messages.success(request, "Registro exitoso. ¡Bienvenido a MetroMed!")
            auth_login(request, user)
            return redirect('home')
    else:
        form = RegistroForm()
        
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/register.html', {'form': form})
    return render(request, 'usuarios/register.html', {'form': form})

@login_required
def home(request):
    context = {}
    if request.user.id_rol and request.user.id_rol.nombre == 'Administrador':
        # Datos para el gráfico de roles
        roles_data = Rol.objects.annotate(num_usuarios=Count('usuario'))
        context['roles_labels'] = [r.nombre for r in roles_data]
        context['roles_counts'] = [r.num_usuarios for r in roles_data]
        
    return render(request, 'usuarios/home.html', context)

@login_required
@role_required('Administrador')
def user_list(request):
    query = request.GET.get('q', '')
    usuarios = Usuario.objects.all().order_by('id_usuario')
    
    if query:
        usuarios = usuarios.filter(
            Q(nombre__icontains=query) | Q(correo__icontains=query)
        )
        
    paginator = Paginator(usuarios, 10) # 10 usuarios por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {'usuarios': page_obj, 'query': query}
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/user_list.html', context)
    return render(request, 'usuarios/user_list_page.html', context)

@login_required
@role_required('Administrador')
def user_create(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario creado exitosamente.")
            return redirect('user_list')
    else:
        form = RegistroForm()
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/user_form.html', {'form': form, 'action': 'Crear'})
    return render(request, 'usuarios/user_form_page.html', {'form': form, 'action': 'Crear'})

@login_required
@role_required('Administrador')
def user_update(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if request.method == 'POST':
        form = RegistroForm(request.POST, instance=usuario)
        # Nota: La contraseña debería ser opcional en update, pero para simplificar
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario actualizado exitosamente.")
            return redirect('user_list')
    else:
        form = RegistroForm(instance=usuario)
        
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/user_form.html', {'form': form, 'action': 'Actualizar'})
    return render(request, 'usuarios/user_form_page.html', {'form': form, 'action': 'Actualizar'})

@login_required
@role_required('Administrador')
def user_delete(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if request.method == 'POST':
        usuario.delete()
        messages.success(request, "Usuario eliminado correctamente.")
        return redirect('user_list')
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('spa'):
        return render(request, 'usuarios/partials/user_confirm_delete.html', {'usuario': usuario})
    return render(request, 'usuarios/user_confirm_delete_page.html', {'usuario': usuario})

@login_required
@role_required('Administrador')
def user_export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="usuarios_metromed.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID', 'Nombre', 'Correo', 'Rol', 'MetroCoins', 'Verificado', 'Fecha Registro'])

    usuarios = Usuario.objects.all().values_list(
        'id_usuario', 'nombre', 'correo', 'id_rol__nombre', 'saldo_metrocoins', 'verificado', 'fecha_registro'
    )
    for usuario in usuarios:
        writer.writerow(usuario)

    return response
