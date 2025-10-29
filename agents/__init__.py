"""
Multi-Agent Workflow System for Claude Code

This system provides a coordinated multi-agent framework for complex development tasks.
Designed to be transferable via GitHub to other Claude Code instances.
"""

from .base import BaseAgent
from .state_manager import StateManager
from .command_router import CommandRouter
from .logger import AgentLogger

__version__ = "1.0.0"
__all__ = ["BaseAgent", "StateManager", "CommandRouter", "AgentLogger"]