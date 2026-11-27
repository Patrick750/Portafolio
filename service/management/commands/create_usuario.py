import os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.hashers import make_password
from service.models import Usuario


class Command(BaseCommand):
    help = 'Guarda o actualiza las credenciales de usuario con contraseña encriptada'

    def add_arguments(self, parser):
        parser.add_argument(
            '--correo',
            type=str,
            default=os.environ.get('ADMIN_EMAIL', 'ortizpatrick750@gmail.com'),
            help='Correo del usuario'
        )
        parser.add_argument(
            '--password',
            type=str,
            default=os.environ.get('ADMIN_PASSWORD', ''),
            help='Contraseña del usuario (o variable de entorno ADMIN_PASSWORD)'
        )

    def handle(self, *args, **options):
        correo = (options['correo'] or '').strip()
        raw_password = options['password']

        if not correo or not raw_password:
            raise CommandError(
                "Debe proporcionar --correo y --password (o definir ADMIN_EMAIL y ADMIN_PASSWORD en el entorno)."
            )

        hashed_password = make_password(raw_password)

        usuario, created = Usuario.objects.update_or_create(
            correo=correo,
            defaults={'contrasena': hashed_password}
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f"Usuario '{correo}' creado exitosamente con contraseña encriptada.")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f"Usuario '{correo}' actualizado exitosamente con contraseña encriptada.")
            )

