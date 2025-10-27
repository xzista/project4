from django.core.management.base import BaseCommand

from mailings.services import send_scheduled_mailings


class Command(BaseCommand):
    help = "Отправляет все запланированные рассылки (вызывать по cron или scheduler)"

    def handle(self, *args, **options):
        successful, failed = send_scheduled_mailings()
        self.stdout.write(
            self.style.SUCCESS(f"Отправлено успешно: {successful}, неуспешно: {failed}")
        )
