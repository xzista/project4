from django.core.management.base import BaseCommand
from mailings.services import send_scheduled_mailings


class Command(BaseCommand):
    help = 'Send scheduled mailings'

    def handle(self, *args, **options):
        self.stdout.write("Запуск отправки запланированных рассылок...")

        successful, failed = send_scheduled_mailings()

        self.stdout.write(
            self.style.SUCCESS(
                f"Рассылки завершены. Успешных: {successful}, Неуспешных: {failed}"
            )
        )