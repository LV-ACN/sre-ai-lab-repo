from .application import ApplicationAgent
from .infrastructure import InfrastructureAgent
from .database import DatabaseAgent
from .observability import ObservabilityAgent

ALL_AGENTS = (ObservabilityAgent, ApplicationAgent, InfrastructureAgent, DatabaseAgent)
