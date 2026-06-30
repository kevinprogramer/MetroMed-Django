from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

class Rol(models.Model):
    id_rol = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = 'roles'
        managed = False

    def __str__(self):
        return self.nombre


class UsuarioManager(BaseUserManager):
    def create_user(self, correo, contrasena=None, **extra_fields):
        if not correo:
            raise ValueError("El correo es obligatorio")
        correo = self.normalize_email(correo)
        user = self.model(correo=correo, **extra_fields)
        user.set_password(contrasena)
        user.save(using=self._db)
        return user

    def create_superuser(self, correo, contrasena=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('verificado', True)
        
        # Asignar rol administrador por defecto si existe
        rol_admin = Rol.objects.filter(nombre='Administrador').first()
        if rol_admin:
            extra_fields.setdefault('id_rol', rol_admin)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser debe tener is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser debe tener is_superuser=True.')

        return self.create_user(correo, contrasena, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    id_usuario = models.AutoField(primary_key=True)
    id_rol = models.ForeignKey(Rol, models.DO_NOTHING, db_column='id_rol', null=True, blank=True)
    nombre = models.CharField(max_length=150)
    correo = models.CharField(unique=True, max_length=255)
    password = models.CharField(db_column='contrasena', max_length=255) # Django auth map
    fecha_registro = models.DateTimeField(default=timezone.now)
    saldo_metrocoins = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    verificado = models.BooleanField(default=False)
    
    # Required for Django auth
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = 'correo'
    REQUIRED_FIELDS = ['nombre']

    class Meta:
        db_table = 'usuarios'
        managed = False

    def __str__(self):
        return self.nombre

class Transaccion(models.Model):
    id_transaccion = models.AutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, models.DO_NOTHING, db_column='id_usuario')
    tipo = models.CharField(max_length=50) # 'Recarga', 'Viaje'
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.CharField(max_length=255, null=True, blank=True)
    fecha = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'transacciones'
        managed = False
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.tipo} - {self.monto} ({self.id_usuario.nombre})"
