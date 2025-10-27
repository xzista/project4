from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


class Command(BaseCommand):
    help = "Создает группу Менеджеры с нужными правами"

    def handle(self, *args, **kwargs):
        group, created = Group.objects.get_or_create(name="Менеджеры")
        if created:
            permissions = Permission.objects.filter(
                codename__in=[
                    "view_mailing",
                    "can_view_all_mailings",
                    "can_disable_mailings",
                ]
            )
            group.permissions.set(permissions)
            self.stdout.write(
                self.style.SUCCESS("Группа 'Менеджеры' создана и права добавлены.")
            )
        else:
            self.stdout.write(self.style.WARNING("Группа 'Менеджеры' уже существует."))
