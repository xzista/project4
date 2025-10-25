from django.core.management.base import BaseCommand, CommandError

from mailings.models import Mailing
from mailings.services import send_mailing


class Command(BaseCommand):
    help = "Отправить рассылку по ID: python manage.py send_mailing <id>"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int, help="ID рассылки")

    def handle(self, *args, **options):
        mailing_id = options["mailing_id"]
        try:
            mailing = Mailing.objects.get(pk=mailing_id)
        except Mailing.DoesNotExist:
            raise CommandError(f"Mailing with id={mailing_id} not found")

        successful, failed = send_mailing(mailing)
        self.stdout.write(
            self.style.SUCCESS(f"Успешно: {successful}, Неуспешно: {failed}")
        )
