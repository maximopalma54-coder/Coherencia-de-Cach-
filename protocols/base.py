from abc import ABC, abstractmethod

class BaseProtocol(ABC):
    @abstractmethod
    def on_processor_access(self, state, operation): ...
    @abstractmethod
    def on_bus_event(self, state, message): ...
    @abstractmethod
    def on_eviction(self, state): ...

    def resolve_fill(self, state, shared):
        """Resolve the initial state using the bus sharing response."""
        return state
