from django.core.management.base import BaseCommand
from django.utils import timezone

from config.settings import EMAIL_HOST_USER
from mailings.models import Mailing
from django.core.mail import send_mail


class Command(BaseCommand):
    help = 'Send scheduled mailings'

    def handle(self, *args, **options):
        now = timezone.now()

        active_mailings = Mailing.objects.filter(
            status=Mailing.STATUS_STARTED,
            first_sent__lte=now,
            end_sent__gte=now
        )

        for mailing in active_mailings:
            self.send_mailing(mailing)

    def send_mailing(self, mailing):
        for recipient in mailing.recipients.all():
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=EMAIL_HOST_USER,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
