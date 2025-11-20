import click
import subprocess
from rich import print
from rich.prompt import Confirm, Prompt
from rich.panel import Panel
from new_django_project.utils import clear_terminal
from new_django_project.ascii_art import END_ART
import os


@click.command()
def main():
    clear_terminal()
    print(' [bold green]🐍 Hey djangonaut! This is the Django project starter (new_django_project) [/]\n')

    project_name = Prompt.ask("* What is your project named?", default="my_django_project")

    project_name_exists = os.path.exists(project_name)
    if project_name_exists:
        print(f"[red]Error:[/] A directory named '{project_name}' already exists. Please choose a different project name.")
        return

    use_virtualenv = Confirm.ask("* Create a virtual environment automatically?", default=True)
    include_apps = Confirm.ask("* Include Django apps?", default=False)
    if include_apps:
        apps = Prompt.ask("* List your Django apps (space separated)", default="")
        app_list = [app.strip() for app in apps.split(" ") if app.strip()]

    include_initial_migrate = Confirm.ask("* Run initial migrations after project creation?", default=True)
    
    include_dockerize = Confirm.ask("* Include Docker setup?", default=False)
    include_envfile = Confirm.ask("* Include .env file for environment variables and envs in settings?", default=True)
    include_static_serving = Confirm.ask("* Setup static files serving?", default=True)
    
    ui_framework = Prompt.ask(
        "* Choose a UI framework",
        choices=["none", "tailwind", "bootstrap"],
        default="none"
        )


    include_rest = Confirm.ask("* Include Django REST Framework?", default=False)
    include_celery = Confirm.ask("* Include Celery + Redis integration?", default=False)

    database = Prompt.ask(
        "* Choose database",
        choices=["sqlite", "postgres", "mysql"],
        default="sqlite"
    )

 
    print("\n[cyan]Creating Django project...[/]")
    subprocess.run(["django-admin", "startproject", project_name])

    if use_virtualenv:
        print("[cyan]Creating virtual environment...[/]")
        subprocess.run(["python3", "-m", "venv", f"{project_name}/venv"])

    if include_apps:
        print(f"[cyan]Creating Django app(s) ...[/]")
        apps_folder = os.path.join(project_name, 'apps')
        os.makedirs(apps_folder, exist_ok=True)
        for app in app_list:
            subprocess.run(["django-admin", "startapp", app], cwd=apps_folder)
            app_dir = os.path.join(apps_folder, app)
            apps_file = os.path.join(app_dir, 'apps.py')
            with open(apps_file, 'r') as f:
                content = f.read()
            content = content.replace(f"name = '{app}'", f"name = 'apps.{app}'")
            with open(apps_file, 'w') as f:
                f.write(content)

            settings_path = os.path.join(project_name, project_name, 'settings.py')
            with open(settings_path, 'r') as f:
                settings_content = f.read()
            settings_content = settings_content.replace("INSTALLED_APPS = [", f"INSTALLED_APPS = [\n    'apps.{app}',")
            with open(settings_path, 'w') as f:
                f.write(settings_content)
            
        print(f"[cyan] ✓ Created and Registred apps: {', '.join(app_list)}[/]")

    if include_dockerize:
        print("[cyan]Setting up Docker...[/]")
        dockerfile_content = f"""# Dockerfile
                                    FROM python:3.9-slim
                                    WORKDIR /app
                                    COPY . /app
                                    RUN pip install -r requirements.txt
                                    CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
"""
        docker_compose_content = f"""# docker-compose.yml
                                    version: '3'
                                    services:
                                        web:
                                            build: .
                                            ports:
                                                - "8000:8000"
                                            volumes:
                                                - .:/app
                                    """
                                            
        with open(os.path.join(project_name, 'Dockerfile'), 'w') as f:
            f.write(dockerfile_content)
        with open(os.path.join(project_name, 'docker-compose.yml'), 'w') as f:
            f.write(docker_compose_content)
    
    print("✨ [bold green]Done! Your Django project is ready.[/]")
    print(f"[green]{END_ART}[/]")