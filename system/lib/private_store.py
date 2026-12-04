# deps: []
# libs: []
# target: MP
"""Private IAM/AC persistence using a selected storage adapter.

The adapter and fixed record key are selected by trusted composition.
This instance must NEVER be registered as a generic CS/STATE mount.
No default policy creation on failed load. Provision explicitly offline.
"""


class PrivateStore:
    def __init__(self, adapter, key, instance_id):
        if (type(key) is not str or not key or type(instance_id) is not str
                or not instance_id):
            raise ValueError("Invalid private store identity")
        self._adapter = adapter
        self._key = key
        self._instance = instance_id

    def load(self):
        found, record = self._adapter.get_entry(self._key)
        if (found is not True or type(record) is not dict
                or set(record) != {"instance", "data"}
                or record["instance"] != self._instance):
            raise ValueError("Private record missing or instance mismatch")
        return record["data"]

    def provision(self, data):
        found, _ = self._adapter.get_entry(self._key)
        if found is not False:
            raise ValueError("Private record already exists")
        self._adapter.set(self._key, {"instance": self._instance, "data": data})
        return True

    def save(self, data):
        self.load()
        self._adapter.set(self._key, {"instance": self._instance, "data": data})
        return True
