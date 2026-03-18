# framework/models.py

class Field:
    def __init__(self, label=None):
        self.label = label

class CharField(Field):
    def __init__(self, label=None, max_length=255):
        super().__init__(label)
        self.max_length = max_length

class IntegerField(Field):
    def __init__(self, label=None):
        super().__init__(label)

class ModelMeta(type):
    """Collect fields automatically when a Model class is defined."""
    def __new__(cls, name, bases, attrs):
        fields = {}
        for key, value in list(attrs.items()):
            if isinstance(value, Field):
                fields[key] = value
                del attrs[key]

        attrs["_meta_fields"] = fields
        return super().__new__(cls, name, bases, attrs)

class Model(metaclass=ModelMeta):
    pass
