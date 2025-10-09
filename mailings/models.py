from django.db import models

class Recipient(models.Model):
    email = models.EmailField(unique=True, verbose_name="Email")
    full_name = models.CharField(
        max_length=100, verbose_name="Полное имя", blank=True, null=True, help_text="Введите ФИО"
    )
    comment = models.CharField(
        max_length=300, verbose_name="Комметарий", blank=True, null=True, help_text="Введите комментарий"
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
    body = models.TextField(verbose_name="Тема письма", help_text="Укажите тему письма")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.subject