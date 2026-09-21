from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.db import models

from config.middleware import get_current_request
from config.utils import get_client_ip
from audit.models import AuditLog
from audit.utils import serialize_model_instance
from assets.models import Actif, Attribution, Licence
from organizations.models import Direction
from django.contrib.auth import get_user_model

User = get_user_model()

# List of models to audit log
AUDITED_MODELS = [Actif, Attribution, Licence, Direction, User]

@receiver(pre_save)
def audit_pre_save(sender, instance, **kwargs):
    if sender not in AUDITED_MODELS:
        return

    # If it's an update, fetch the old state from the DB
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            instance._old_state = serialize_model_instance(old_instance)
        except sender.DoesNotExist:
            instance._old_state = {}
    else:
        instance._old_state = {}

@receiver(post_save)
def audit_post_save(sender, instance, created, **kwargs):
    if sender not in AUDITED_MODELS:
        return

    request = get_current_request()
    user = None
    ip_address = None
    user_agent = None
    user_email = None

    if request:
        if request.user and request.user.is_authenticated:
            user = request.user
            user_email = request.user.email
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')

    action = "CREATE" if created else "UPDATE"
    entity = sender.__name__
    entity_id = str(instance.pk)

    old_state = getattr(instance, '_old_state', {})
    new_state = serialize_model_instance(instance)

    # For password security: make sure we NEVER log passwords (OWASP A09)
    if 'password' in old_state:
        old_state['password'] = '********'
    if 'password' in new_state:
        new_state['password'] = '********'
    if 'cle_licence' in old_state:
        old_state['cle_licence'] = '********'
    if 'cle_licence' in new_state:
        new_state['cle_licence'] = '********'

    # Special logic: status changes
    if not created and sender == Actif:
        old_status = old_state.get('statut')
        new_status = new_state.get('statut')
        if old_status != new_status:
            action = f"STATUS_CHANGE_{old_status}_TO_{new_status}".upper()

    AuditLog.objects.create(
        user=user,
        user_email=user_email,
        action=action,
        entity=entity,
        entity_id=entity_id,
        old_state=old_state,
        new_state=new_state,
        ip_address=ip_address,
        user_agent=user_agent
    )

@receiver(post_delete)
def audit_post_delete(sender, instance, **kwargs):
    if sender not in AUDITED_MODELS:
        return

    request = get_current_request()
    user = None
    ip_address = None
    user_agent = None
    user_email = None

    if request:
        if request.user and request.user.is_authenticated:
            user = request.user
            user_email = request.user.email
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')

    old_state = serialize_model_instance(instance)
    if 'password' in old_state:
        old_state['password'] = '********'
    if 'cle_licence' in old_state:
        old_state['cle_licence'] = '********'

    AuditLog.objects.create(
        user=user,
        user_email=user_email,
        action="DELETE",
        entity=sender.__name__,
        entity_id=str(instance.pk),
        old_state=old_state,
        new_state={},
        ip_address=ip_address,
        user_agent=user_agent
    )
