from django.forms import (
    Form, CharField, EmailField, Textarea,
    TextInput, EmailInput, ValidationError)
from django.core.validators import RegexValidator
from recontact.recaptcha import verify_recaptcha
import re

NoClickBait = RegexValidator(
    regex=r'(?i)https?://\S+|([a-z0-9][a-z0-9-]{1,61}\.)+[a-z]{2,12}(?!\.[a-z]\b)(?:/\S*)?',
    message='Please remove all URLs.',
    inverse_match=True)
NoEmails = RegexValidator(
    regex=r'(?i)[\w.+-]+@([a-z0-9-]+\.)+[a-z]{2,12}\b|(^|(?<=\s))@[a-z0-9_.]{1,30}\b',
    message='Please remove email addresses and social media handles.',
    inverse_match=True)

recontact_validators = [NoClickBait, NoEmails]

try:
    from django.conf import settings
    debug = getattr(settings, 'DEBUG', False)
    config = getattr(settings, 'RECONTACT_CONFIG', {})
    secret_key = config.get('secret_key')
    if config.get('allow_click_bait', False):
        recontact_validators = []
except:
    pass

class RecontactForm(Form):
    """
    Django form which collects data for a contact email message.
    """
    sender = CharField(label='', widget=TextInput(
        attrs={'placeholder': 'Your Name', 'class': 'recontact'}),
        validators=recontact_validators)

    reply_to = EmailField(label='', widget=EmailInput(
        attrs={'placeholder': 'Your Email Address',
               'required': 'required',
               'class': 'recontact'}))

    subject = CharField(label='', widget=TextInput(
        attrs={'placeholder': 'Subject', 'class': 'recontact'}),
        validators=recontact_validators)

    message = CharField(label='', widget=Textarea(
        attrs={'placeholder': 'Message', 'class': 'recontact'}),
        validators=recontact_validators)

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request

    def clean(self):
        cleaned_data = super(RecontactForm, self).clean()
        # Don't make people do the recaptcha twice.
        assert self.request is not None
        if self.request and self.request.session.get('recaptcha_ok'):
            return cleaned_data
        token = self.data.get('g-recaptcha-response')
        if debug and not secret_key:
            raise ValidationError(
                'Sorry! This form is not working.'
            )
        if not token:
            raise ValidationError(
                'Please complete the reCAPTCHA.'
            )
        if verify_recaptcha(token, secret_key):
            if self.request:
                self.request.session['recaptcha_ok'] = True
        else:
            raise forms.ValidationError(
                "ReCAPTCHA failed. Please resubmit."
            )
        return cleaned_data
