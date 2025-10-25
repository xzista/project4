from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from mailings.models import Mailing, MailingAttempt


def send_mailing(mailing):
    """
    Отправляет рассылку всем получателям и создает записи о попытках.
    Возвращает (successful_count, failed_count).
    """
    successful_sends = 0
    failed_sends = 0

    recipients = mailing.recipients.filter(owner=mailing.owner)

    for recipient in recipients:
        try:
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=getattr(
                    settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"
                ),
                recipient_list=[recipient.email],
                fail_silently=False,
            )

            MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_SUCCESS,
                server_response="Сообщение успешно доставлено",
            )
            successful_sends += 1

        except Exception as e:
            MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_FAILED,
                server_response=str(e),
            )
            failed_sends += 1

    return successful_sends, failed_sends


def send_scheduled_mailings():
    """
    Отправляет все активные рассылки (status=Запущена, first_sent <= now <= end_sent)
    Возвращает (total_successful, total_failed)
    """
    now = timezone.now()
    active_mailings = Mailing.objects.filter(
        status=Mailing.STATUS_STARTED, first_sent__lte=now, end_sent__gte=now
    )

    total_successful = 0
    total_failed = 0

    for mailing in active_mailings:
        successful, failed = send_mailing(mailing)
        total_successful += successful
        total_failed += failed

        if mailing.end_sent < timezone.now():
            mailing.status = Mailing.STATUS_COMPLETED
            mailing.save(update_fields=["status"])

    return total_successful, total_failed
