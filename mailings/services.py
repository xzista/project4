from django.core.mail import send_mail
from django.utils import timezone
from mailings.models import Mailing, MailingAttempt


def send_mailing(mailing):
    """
    Отправляет рассылку всем получателям и создает записи о попытках
    """
    successful_sends = 0
    failed_sends = 0

    for recipient in mailing.recipients.all():
        try:
            # Отправка email
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email='noreply@yourdomain.com',  # Замените на ваш email
                recipient_list=[recipient.email],
                fail_silently=False,
            )

            MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_SUCCESS,
                server_response='Сообщение успешно доставлено'
            )
            successful_sends += 1

        except Exception as e:
            MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_FAILED,
                server_response=str(e)
            )
            failed_sends += 1

    return successful_sends, failed_sends


def send_scheduled_mailings():
    """
    Отправляет все запланированные рассылки
    """
    now = timezone.now()

    active_mailings = Mailing.objects.filter(
        status=Mailing.STATUS_STARTED,
        first_sent__lte=now,
        end_sent__gte=now
    )

    total_successful = 0
    total_failed = 0

    for mailing in active_mailings:
        successful, failed = send_mailing(mailing)
        total_successful += successful
        total_failed += failed

    return total_successful, total_failed