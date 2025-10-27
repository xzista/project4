from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_control
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import MailingForm, MessageForm, RecipientForm
from .models import Mailing, MailingAttempt, Message, Recipient
from .services import send_mailing


@method_decorator(cache_control(public=True, max_age=60), name="dispatch")
class HomePageView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user if self.request.user.is_authenticated else None

        if user and user.is_authenticated and not user.is_staff:
            mailings = Mailing.objects.filter(owner=user)
            recipients = Recipient.objects.filter(owner=user)
            attempts = MailingAttempt.objects.filter(mailing__owner=user)
        else:
            mailings = Mailing.objects.all()
            recipients = Recipient.objects.all()
            attempts = MailingAttempt.objects.all()

        context["total_mailings"] = mailings.count()
        context["active_mailings"] = mailings.filter(
            status=Mailing.STATUS_STARTED
        ).count()
        context["unique_clients"] = recipients.count()
        context["total_messages"] = Message.objects.count()
        context["successful_attempts"] = attempts.filter(
            status=MailingAttempt.STATUS_SUCCESS
        ).count()
        context["failed_attempts"] = attempts.filter(
            status=MailingAttempt.STATUS_FAILED
        ).count()
        return context


# CRUD для рассылок
class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = "mailing_list.html"
    context_object_name = "mailings"
    paginate_by = 10

    def get_queryset(self):
        qs = Mailing.objects.select_related("message", "owner").prefetch_related(
            "recipients"
        )
        if self.request.user.is_staff:
            return qs.order_by("-first_sent")
        return qs.filter(owner=self.request.user).order_by("-first_sent")


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    template_name = "mailing_form.html"
    form_class = MailingForm
    success_url = reverse_lazy("emailing:mailing_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        form.instance.status = Mailing.STATUS_CREATED
        response = super().form_valid(form)
        return response

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_staff:
            form.fields["recipients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )
        return form


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    model = Mailing
    template_name = "mailing_form.html"
    form_class = MailingForm
    success_url = reverse_lazy("emailing:mailing_list")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_staff:
            form.fields["recipients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )
        return form


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    model = Mailing
    template_name = "mailing_confirm_delete.html"
    success_url = reverse_lazy("emailing:mailing_list")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)


class MailingDetailView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = "mailing_detail.html"
    context_object_name = "mailing"

    def get_queryset(self):
        qs = (
            super()
            .get_queryset()
            .select_related("message", "owner")
            .prefetch_related("recipients")
        )
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)


# CRUD для клиентов
class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient
    template_name = "recipient_list.html"
    context_object_name = "recipients"
    paginate_by = 10

    def get_queryset(self):
        qs = Recipient.objects.all()
        if self.request.user.is_staff:
            return qs.order_by("email")
        return qs.filter(owner=self.request.user).order_by("email")


class RecipientDetailView(LoginRequiredMixin, DetailView):
    model = Recipient
    template_name = "recipient_detail.html"
    context_object_name = "recipient"


class RecipientCreateView(LoginRequiredMixin, CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "recipient_form.html"
    success_url = reverse_lazy("emailing:recipient_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "recipient_form.html"
    success_url = reverse_lazy("emailing:recipient_list")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    model = Recipient
    template_name = "recipient_confirm_delete.html"
    success_url = reverse_lazy("emailing:recipient_list")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)


# CRUD для сообщений
class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = "message_list.html"
    context_object_name = "messages"
    paginate_by = 10


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    template_name = "message_form.html"
    form_class = MessageForm
    success_url = reverse_lazy("emailing:message_list")


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    template_name = "message_form.html"
    form_class = MessageForm
    success_url = reverse_lazy("emailing:message_list")


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    model = Message
    template_name = "message_confirm_delete.html"
    success_url = reverse_lazy("emailing:message_list")


# Просмотр попыток рассылок
class MailingAttemptListView(LoginRequiredMixin, ListView):
    model = MailingAttempt
    template_name = "attempt_list.html"
    context_object_name = "attempts"
    paginate_by = 15

    def get_queryset(self):
        qs = MailingAttempt.objects.select_related("mailing", "recipient").order_by(
            "-attempt_time"
        )
        if self.request.user.is_staff:
            return qs
        return qs.filter(mailing__owner=self.request.user)


# View для отправки рассылки по требованию
class SendMailingView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = "send_mailing.html"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(owner=self.request.user)

    def get(self, request, *args, **kwargs):
        mailing = self.get_object()

        now = timezone.now()
        if mailing.end_sent < now:
            mailing.status = Mailing.STATUS_COMPLETED
            mailing.save(update_fields=["status"])
            context = {
                "mailing": mailing,
                "successful_sends": 0,
                "failed_sends": 0,
                "message": "Время рассылки прошло — она помечена как завершённая.",
            }
            return self.render_to_response(context)

        if mailing.status == Mailing.STATUS_CREATED:
            mailing.status = Mailing.STATUS_STARTED
            mailing.save(update_fields=["status"])

        successful, failed = send_mailing(mailing)

        if mailing.end_sent < timezone.now():
            mailing.status = Mailing.STATUS_COMPLETED
            mailing.save(update_fields=["status"])

        context = {
            "mailing": mailing,
            "successful_sends": successful,
            "failed_sends": failed,
        }
        return self.render_to_response(context)
