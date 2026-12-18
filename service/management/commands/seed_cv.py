"""
Comando: seed_cv
================
Pobla la base de datos con la información del CV (Contacto, Proyectos,
Categorías y Skills/Tools).

Uso:
  python manage.py seed_cv                   # Inserta o actualiza sin duplicar
  python manage.py seed_cv --preview         # Solo muestra los datos, no modifica la BD
  python manage.py seed_cv --reset --confirm # Borra Contacto, Proyectos, Categorías y Tools y re-siembra
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from service.models import Categoria, Contacto, Proyecto, Tool


CONTACTO_DATA = {
    "correo": "ortizpatrick750@gmail.com",
    "link": "https://patrick.workingdevs.tech",
    "github": "https://github.com/Patrick750",
}

PROYECTOS_DATA = [
    {
        "nombre": "Sistema de Gestión de RRHH y Nómina para PYMES (SAS)",
        "descripcion": (
            "Sistema de RRHH y nómina dirigido a pequeñas y medianas empresas (SAS) "
            "en Neiva, Colombia (Proyecto académico ADSO 220501094), desarrollado bajo "
            "metodología Scrum + Kanban con automatización de liquidación de nómina "
            "conforme al Código Sustantivo del Trabajo (CST) colombiano."
        ),
        "reto": (
            "Implementar control de asistencia mediante reconocimiento facial con "
            "validación GPS, automatizar la liquidación de nómina conforme al CST "
            "colombiano y diseñar el modelo de base de datos en PostgreSQL (11 tablas, "
            "13 relaciones) junto con un sistema de diseño con tokens de color "
            "compatibles con Figma y CSS."
        ),
        "herramientas": [
            "PostgreSQL",
            "Reconocimiento Facial",
            "GPS",
            "Figma",
            "CSS",
            "Scrum",
            "Kanban",
        ],
        "demo": "",
        "github": "https://github.com/Patrick750",
        "estado": True,
    },
    {
        "nombre": "Amazonia Viva — Plataforma de Turismo",
        "descripcion": (
            "Marketplace turístico multi-rol (B2C/B2B) con Django 6 (DRF), Vue 3 "
            "(Tailwind CSS) y PostgreSQL, integrando cumplimiento de normas técnicas "
            "de turismo de aventura (NTC), autenticación JWT con rotación/lista negra "
            "y reportes automatizados (ReportLab/OpenPyXL)."
        ),
        "reto": (
            "Implementar un motor transaccional financiero y de reservas con "
            "idempotencia criptográfica (UUID + SHA-256) y bloqueos pesimistas "
            "(select_for_update) para prevenir sobreventa integrando pasarela Wompi "
            "(webhooks firmados), reserva temporal de cupos y billetera virtual; "
            "desarrollar trazado GPS offline-first con Leaflet; y orquestar producción "
            "en Docker Compose (5 contenedores) con CI/CD en GitHub Actions."
        ),
        "herramientas": [
            "Django 6",
            "DRF",
            "Vue 3",
            "Tailwind CSS",
            "PostgreSQL",
            "JWT",
            "Wompi",
            "Leaflet",
            "Docker Compose",
            "Nginx",
            "Gunicorn",
            "GitHub Actions",
            "ReportLab",
            "OpenPyXL",
        ],
        "demo": "",
        "github": "https://github.com/Patrick750",
        "estado": True,
    },
    {
        "nombre": "CRUD Personal — Aplicación Offline-First",
        "descripcion": (
            "Aplicación offline-first construida con React/Vite y Django, usando "
            "Capacitor para Android y sincronización entre NeonDB (PostgreSQL) y "
            "SQLite local."
        ),
        "reto": (
            "Garantizar operación offline-first con SQLite local y sincronización "
            "confiable hacia NeonDB (PostgreSQL) en Android mediante Capacitor."
        ),
        "herramientas": [
            "React",
            "Vite",
            "Django",
            "Capacitor",
            "Android",
            "PostgreSQL",
            "NeonDB",
            "SQLite",
        ],
        "demo": "",
        "github": "https://github.com/Patrick750",
        "estado": True,
    },
]

SKILLS_DATA = [
    {
        "categoria": "Lenguajes de Programación y Frameworks",
        "skills": [
            {
                "area": "Backend y APIs",
                "herramientas": "Python, Django, Django REST Framework, C#, .NET Core, ASP.NET",
                "progreso": 85,
            },
            {
                "area": "Frontend",
                "herramientas": "Vue.js, React, Vite, Tailwind CSS",
                "progreso": 78,
            },
        ],
    },
    {
        "categoria": "Bases de Datos, DevOps y Servidores",
        "skills": [
            {
                "area": "Gestión de Bases de Datos",
                "herramientas": "PostgreSQL (NeonDB), SQLite",
                "progreso": 85,
            },
            {
                "area": "Contenedores, CI/CD y Versionamiento",
                "herramientas": "Docker, Docker Compose, Git, GitHub, GitHub Actions (pipelines CI/CD)",
                "progreso": 85,
            },
            {
                "area": "Configuración de Servidores",
                "herramientas": "Despliegue y administración Linux (VPS/SSH), Nginx, Gunicorn",
                "progreso": 80,
            },
        ],
    },
    {
        "categoria": "Sistemas Operativos",
        "skills": [
            {
                "area": "Entornos Linux",
                "herramientas": "Uso, actualización y configuración de Fedora Linux y Arch Linux",
                "progreso": 82,
            },
        ],
    },
    {
        "categoria": "Inteligencia Artificial y Agentes Autónomos",
        "skills": [
            {
                "area": "Orquestación y Co-pilotaje (Intermedio – Avanzado)",
                "herramientas": "Google Antigravity, Claude Code, OpenClaw, Codebuff, MCP (Model Context Protocol), Chrome DevTools",
                "progreso": 88,
            },
        ],
    },
    {
        "categoria": "Ecosistema de Modding y Optimización",
        "skills": [
            {
                "area": "Modding y Rendimiento (Videojuegos)",
                "herramientas": "Forge, Configuración de Shaders, Herramientas de optimización de rendimiento",
                "progreso": 75,
            },
        ],
    },
    {
        "categoria": "Metodologías y Conceptos de Arquitectura",
        "skills": [
            {
                "area": "Diseño y Planificación",
                "herramientas": "Arquitectura full-stack, Diseño de arquitectura de bases de datos, Gestión de roles de usuario",
                "progreso": 85,
            },
            {
                "area": "Integraciones y Metodologías",
                "herramientas": "Integración de APIs, Manejo de formatos de archivos bancarios, Metodología ágil (Scrum/Kanban)",
                "progreso": 82,
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Pobla la base de datos con los datos del CV (Contacto, Proyectos, Categorías y Tools)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--preview",
            action="store_true",
            help="Muestra los datos que se insertarían sin modificar la base de datos.",
        )
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Elimina los registros actuales de Contacto, Proyecto, Tool y Categoria antes de insertar.",
        )
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Confirma la ejecución de --reset sin solicitar confirmación interactiva.",
        )

    def handle(self, *args, **options):
        if options["preview"]:
            self._print_preview()
            return

        if options["reset"]:
            if not options["confirm"]:
                resp = input(
                    "⚠️  --reset eliminará Contacto, Proyectos, Tools y Categorías existentes. "
                    "Escribe 'SI' para continuar: "
                )
                if resp.strip() != "SI":
                    self.stdout.write(self.style.WARNING("Operación cancelada."))
                    return

        with transaction.atomic():
            if options["reset"]:
                Tool.objects.all().delete()
                Categoria.objects.all().delete()
                Proyecto.objects.all().delete()
                Contacto.objects.all().delete()
                self.stdout.write(self.style.WARNING("Registros anteriores eliminados."))

            contacto, c_created = Contacto.objects.update_or_create(
                correo=CONTACTO_DATA["correo"],
                defaults={
                    "link": CONTACTO_DATA["link"],
                    "github": CONTACTO_DATA["github"],
                },
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f"Contacto {'creado' if c_created else 'actualizado'}: {contacto.correo}"
                )
            )

            p_created_count = 0
            p_updated_count = 0
            for item in PROYECTOS_DATA:
                _, created = Proyecto.objects.update_or_create(
                    nombre=item["nombre"],
                    defaults={
                        "descripcion": item["descripcion"],
                        "reto": item["reto"],
                        "herramientas": item["herramientas"],
                        "demo": item["demo"],
                        "github": item["github"],
                        "estado": item["estado"],
                    },
                )
                if created:
                    p_created_count += 1
                else:
                    p_updated_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"Proyectos: {p_created_count} creados, {p_updated_count} actualizados."
                )
            )

            cat_created = 0
            tool_created = 0
            tool_updated = 0
            for block in SKILLS_DATA:
                categoria, created = Categoria.objects.get_or_create(
                    nombre=block["categoria"]
                )
                if created:
                    cat_created += 1

                for skill in block["skills"]:
                    _, t_created = Tool.objects.update_or_create(
                        area=skill["area"],
                        id_categorias=categoria,
                        defaults={
                            "herramientas": skill["herramientas"],
                            "progreso": skill["progreso"],
                        },
                    )
                    if t_created:
                        tool_created += 1
                    else:
                        tool_updated += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"Categorías nuevas: {cat_created} | Tools: {tool_created} creados, {tool_updated} actualizados."
                )
            )

    def _print_preview(self):
        self.stdout.write(self.style.WARNING("=== PREVIEW (sin cambios en BD) ==="))
        self.stdout.write(f"Contacto: {CONTACTO_DATA}")
        self.stdout.write(f"Proyectos ({len(PROYECTOS_DATA)}):")
        for p in PROYECTOS_DATA:
            self.stdout.write(f"  - {p['nombre']} ({len(p['herramientas'])} herramientas)")
        self.stdout.write(f"Categorías ({len(SKILLS_DATA)}):")
        for block in SKILLS_DATA:
            self.stdout.write(f"  - {block['categoria']} ({len(block['skills'])} skills)")
