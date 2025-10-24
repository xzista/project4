from django.db import models
from django.utils import timezone


class Recipient(models.Model):
    email = models.EmailField(unique=True, verbose_name="Email")
    full_name = models.CharField(
        max_length=100, verbose_name="Полное имя", blank=True, null=True, help_text="Введите ФИО"
    )
    comment = models.TextField(
        verbose_name="Комментарий", blank=True, null=True, help_text="Введите комментарий"
    )

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"

    def __str__(self):
        return f'Почта: {self.email}, имя: {self.full_name}'


class Message(models.Model):
    subject = models.CharField(
        max_length=100, verbose_name="Тема письма", help_text="Укажите тему письма", default='Без названия'
    )
    body = models.TextField(verbose_name="Текст письма", help_text="Введите текст письма")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    STATUS_CREATED = 'Создана'
    STATUS_STARTED = 'Запущена'
    STATUS_COMPLETED = 'Завершена'

    STATUS_CHOICES = [
        (STATUS_CREATED, 'Создана'),
        (STATUS_STARTED, 'Запущена'),
        (STATUS_COMPLETED, 'Завершена'),
    ]

    first_sent = models.DateTimeField(
        default=timezone.now,
        verbose_name="Дата и время первой отправки"
    )
    end_sent = models.DateTimeField(
        verbose_name="Дата и время окончания отправки"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="Статус"
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        verbose_name="Сообщение"
    )
    recipients = models.ManyToManyField(
        Recipient,
        verbose_name="Получатели"
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"

    def __str__(self):
        return f"Рассылка {self.id} - {self.status}"