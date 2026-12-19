"""Process-local bounded circuits; existing durable outboxes own retries."""

import threading
import time
from collections import OrderedDict
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from aegis_api.telemetry import PROVIDERS, provider_attempt, runtime


class CircuitOpen(Exception):
    def __init__(self, retry_after: float) -> None:
        super().__init__("Provider circuit open")
        self.retry_after = max(1.0, retry_after)


@dataclass
class State:
    failures: int = 0
    until: float = 0
    probe: bool = False
    generation: int = 0
    active: int = 0


class Circuits:
    def __init__(self, threshold: int = 5, cooldown: float = 30) -> None:
        self.threshold, self.cooldown = threshold, cooldown
        self.lock = threading.Lock()
        self.states: OrderedDict[tuple[str, str], State] = OrderedDict()

    @contextmanager
    def guard(self, provider: str, scope: str = "shared") -> Iterator[None]:
        if provider not in PROVIDERS:
            raise ValueError("Unknown provider")
        key = provider, scope
        with self.lock:
            if key not in self.states and len(self.states) >= 512:
                # Never evict an open/probing circuit to admit hostile destinations.
                closed = next(
                    (k for k, s in self.states.items() if not s.until and not s.active),
                    None,
                )
                if closed is None:
                    runtime.observe_provider(provider, "open", 0)
                    raise CircuitOpen(self.cooldown)
                del self.states[closed]
            state = self.states.setdefault(key, State())
            self.states.move_to_end(key)
            now = time.monotonic()
            if state.until > now or state.probe:
                runtime.observe_provider(provider, "open", 0)
                raise CircuitOpen(state.until - now)
            if state.until:
                state.probe = True
            generation = state.generation
            state.active += 1
        try:
            with provider_attempt(provider):
                yield
        except Exception:
            with self.lock:
                if state.generation == generation:
                    state.failures += 1
                    if state.probe or state.failures >= self.threshold:
                        state.until = time.monotonic() + self.cooldown
                        state.generation += 1
                    state.probe = False
            raise
        else:
            with self.lock:
                if state.generation == generation:
                    state.failures, state.until, state.probe = 0, 0, False
        finally:
            # Cancellation releases the probe without consuming its retry budget.
            with self.lock:
                state.active -= 1
                if state.generation == generation:
                    state.probe = False


circuits = Circuits()
