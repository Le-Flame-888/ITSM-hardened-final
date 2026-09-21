import json
from django.forms.models import model_to_dict
from django.core.serializers.json import DjangoJSONEncoder
import uuid

def serialize_model_instance(instance):
    """Safely converts model fields to a serializable dict."""
    if not instance:
        return {}
    data = model_to_dict(instance)
    # Handle UUIDs and date/time objects
    clean_data = {}
    for key, value in data.items():
        if isinstance(value, uuid.UUID):
            clean_data[key] = str(value)
        elif hasattr(value, 'isoformat'): # date, datetime
            clean_data[key] = value.isoformat()
        else:
            try:
                # Test json serializability
                json.dumps(value, cls=DjangoJSONEncoder)
                clean_data[key] = value
            except TypeError:
                clean_data[key] = str(value)
    return clean_data
