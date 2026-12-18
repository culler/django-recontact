from django.forms import (
    Form, CharField, EmailField, Textarea,
    TextInput, EmailInput, ValidationError)
from django.core.validators import RegexValidator
from recontact.recaptcha import verify_recaptcha

NoClickBait = RegexValidator(regex=r'https?:|[A-z]+\.[A-z]+',
                             message='Please remove all URLs.',
                             inverse_match=True)
NoEmails = RegexValidator(regex='@',
    message='Please remove email addresses and social media handles.',
    inverse_match=True)

recontact_validators = [NoClickBait, NoEmails]

try:
    from django.conf import settings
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
        attrs={'placeholder': 'Your email address',
               'required': 'required',
               'class': 'recontact'}))

    subject = CharField(label='', widget=TextInput(
        attrs={'placeholder': 'Subject', 'class': 'recontact'}),
        validators=recontact_validators)

    message = CharField(label='', widget=Textarea(
        attrs={'placeholder': 'Message', 'class': 'recontact'}),
        validators=recontact_validators)

    def clean(self):
        cleaned_data = super(RecontactForm, self).clean()
        if self.errors:
            return cleaned_data
        token = self.data.get('g-recaptcha-response')
        if not token:
            raise ValidationError(
                'Please complete the reCAPTCHA challenge.'
            )
        if not secret_key:
            raise ValidationError(
                'The contact form is temporarily unavailable.'
            )
        if not verify_recaptcha(token, secret_key):
            raise ValidationError(
                'reCAPTCHA verification failed. Please try again.'
            )
        return cleaned_data
