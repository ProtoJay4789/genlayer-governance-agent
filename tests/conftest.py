"""
Conftest for pytest - mocks genlayer module for testing.
"""

import sys
from unittest.mock import MagicMock


class MockStorageDescriptor:
    """Descriptor that mimics GenLayer Storage class attributes."""

    def __init__(self, type_arg=None):
        self.type_arg = type_arg
        self.name = None

    def __set_name__(self, owner, name):
        self.name = name

    def _make_default(self):
        if self.type_arg is dict:
            return {}
        elif self.type_arg is list:
            return []
        return {}

    def __get__(self, instance, owner):
        if instance is None:
            return self
        attr_name = f'_genlayer_storage_{self.name}'
        if not hasattr(instance, attr_name):
            setattr(instance, attr_name, self._make_default())
        storage_obj = getattr(instance, attr_name)
        return MockStorageInstance(storage_obj, self.type_arg, instance, attr_name)

    def __set__(self, instance, value):
        attr_name = f'_genlayer_storage_{self.name}'
        current = getattr(instance, attr_name, None)
        if current is value:
            # Same object reference — mutation already applied, nothing to do
            return
        if current is not None and isinstance(current, dict) and isinstance(value, dict):
            current.clear()
            current.update(value)
        elif current is not None and isinstance(current, list) and isinstance(value, list):
            current.clear()
            current.extend(value)
        else:
            setattr(instance, attr_name, value)


class MockStorageInstance:
    """Mimics GenLayer Storage instance — transparent wrapper around dict/list."""

    def __init__(self, data, type_arg=None, owner=None, attr_name=None):
        self._data = data
        self._type_arg = type_arg
        self._owner = owner
        self._attr_name = attr_name

    def get_or_default(self, default=None):
        if self._data is None:
            return default if default is not None else ({} if self._type_arg is dict else [] if self._type_arg is list else None)
        return self._data

    def __setitem__(self, key, value):
        """Support dict-style assignment: storage[key] = value"""
        self._data[key] = value

    def __getitem__(self, key):
        """Support dict/list-style access: storage[key]"""
        return self._data[key]

    def __contains__(self, key):
        return key in self._data

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(self._data)

    def __repr__(self):
        return f"MockStorageInstance({self._data!r})"


class MockStorageFactory:
    """
    Callable that produces MockStorageDescriptors.
    Supports Storage[dict](), Storage[list](), etc.
    """

    def __init__(self, type_arg):
        self._type_arg = type_arg

    def __call__(self):
        """Storage[dict]() returns a descriptor."""
        return MockStorageDescriptor(type_arg=self._type_arg)

    def __getitem__(self, key):
        """Support nested subscripting if needed."""
        return MockStorageFactory(key)


class MockStorage:
    """Mock GenLayer Storage class."""

    def __class_getitem__(cls, type_arg):
        """Storage[dict] returns a factory that when called produces a descriptor."""
        return MockStorageFactory(type_arg)


# Create mock genlayer module
mock_genlayer = MagicMock()
mock_genlayer.Storage = MockStorage
mock_genlayer.contract = lambda cls: cls
mock_genlayer.gl = MagicMock()

# Install mock before any imports
sys.modules['genlayer'] = mock_genlayer
