class ModelRegistry:
    def __init__(self):
        self.models = {}
        self.active_version = None

    def register(self, version: str, model: dict):
        self.models[version] = model
        self.active_version = version

    def rollback(self, version: str):
        if version not in self.models:
            raise ValueError("Version not found")
        self.active_version = version

    def get_active(self) -> dict:
        if not self.active_version:
            return {}
        return self.models[self.active_version]
