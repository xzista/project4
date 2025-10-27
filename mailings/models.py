from django.conf import settings
from django.db import models
from django.utils import timezone


class Recipient(models.Model):
    email = models.EmailField(unique=True, verbose_name="Email")
    full_name = models.CharField(
        max_length=100,
        verbose_name="Полное имя",
        blank=True,
        null=True,
        help_text="Введите ФИО",
    )
    comment = models.TextField(
        verbose_name="Комментарий",
        blank=True,
        null=True,
        help_text="Введите комментарий",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipients",
        verbose_name="Владелец",
        default=1,
    )

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"

    def __str__(self):
        return f"Почта: {self.email}, имя: {self.full_name}"


class Message(models.Model):
    subject = models.CharField(
        max_length=100,
        verbose_name="Тема письма",
        help_text="Укажите тему письма",
        default="Без названия",
    )
    body = models.TextField(
        verbose_name="Текст письма", help_text="Введите текст письма"
    )

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.subject


class MailingAttempt(models.Model):
    STATUS_SUCCESS = "Успешно"
    STATUS_FAILED = "Не успешно"

    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Успешно"),
        (STATUS_FAILED, "Не успешно"),
    ]

    attempt_time = models.DateTimeField(
        default=timezone.now, verbose_name="Дата и время попытки"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, verbose_name="Статус"
    )
    server_response = models.TextField(
        blank=True, null=True, verbose_name="Ответ почтового сервера"
    )
    mailing = models.ForeignKey(
        "Mailing",
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="Рассылка",
    )
    recipient = models.ForeignKey(
        "Recipient", on_delete=models.CASCADE, verbose_name="Получатель"
    )

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"
        ordering = ["-attempt_time"]

    def __str__(self):
        return f"Попытка {self.id} - {self.status} - {self.attempt_time}"


class Mailing(models.Model):
    STATUS_CREATED = "Создана"
    STATUS_STARTED = "Запущена"
    STATUS_COMPLETED = "Завершена"

    STATUS_CHOICES = [
        (STATUS_CREATED, "Создана"),
        (STATUS_STARTED, "Запущена"),
        (STATUS_COMPLETED, "Завершена"),
    ]

    first_sent = models.DateTimeField(
        default=timezone.now, verbose_name="Дата и время первой отправки"
    )
    end_sent = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="Статус",
    )
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE, verbose_name="Сообщение"
    )
    recipients = models.ManyToManyField(Recipient, verbose_name="Получатели")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
        default=1,
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [
            ("can_view_all_mailings", "Может просматривать все рассылки"),
            ("can_disable_mailings", "Может отключать рассылки"),
        ]

    def __str__(self):
        return f"Рассылка {self.id} - {self.status}"

    def get_successful_attempts_count(self):
        """Количество успешных попыток для этой рассылки"""
        return self.attempts.filter(status=MailingAttempt.STATUS_SUCCESS).count()

    def get_failed_attempts_count(self):
        """Количество неуспешных попыток для этой рассылки"""
        return self.attempts.filter(status=MailingAttempt.STATUS_FAILED).count()

    def get_total_attempts_count(self):
        """Общее количество попыток для этой рассылки"""
        return self.attempts.count()
