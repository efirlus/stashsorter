"""
Template Manager for managing sort templates.

This module provides functionality to load, save, and manage sorting templates
from both built-in and user-created sources.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from lib.logger import get_logger

logger = get_logger(__name__)


class TemplateManager:
    """Manages sorting templates from builtin and user files."""

    def __init__(self, templates_dir: str = "templates"):
        """
        Initialize TemplateManager.

        Args:
            templates_dir: Directory containing template JSON files
        """
        self.templates_dir = Path(templates_dir)
        self.builtin_file = self.templates_dir / "builtin_templates.json"
        self.user_file = self.templates_dir / "user_templates.json"

        self.builtin_templates: List[Dict[str, Any]] = []
        self.user_templates: List[Dict[str, Any]] = []

        self._ensure_templates_dir()
        self._load_templates()

    def _ensure_templates_dir(self):
        """Ensure templates directory exists."""
        if not self.templates_dir.exists():
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created templates directory: {self.templates_dir}")

        # Create user templates file if it doesn't exist
        if not self.user_file.exists():
            self._save_user_templates([])
            logger.info(f"Created user templates file: {self.user_file}")

    def _load_templates(self):
        """Load templates from both builtin and user files."""
        # Load builtin templates
        if self.builtin_file.exists():
            try:
                with open(self.builtin_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.builtin_templates = data.get("templates", [])
                    logger.info(f"Loaded {len(self.builtin_templates)} builtin templates")
            except Exception as e:
                logger.error(f"Failed to load builtin templates: {e}")
                self.builtin_templates = []
        else:
            logger.warning(f"Builtin templates file not found: {self.builtin_file}")

        # Load user templates
        if self.user_file.exists():
            try:
                with open(self.user_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_templates = data.get("templates", [])
                    logger.info(f"Loaded {len(self.user_templates)} user templates")
            except Exception as e:
                logger.error(f"Failed to load user templates: {e}")
                self.user_templates = []

    def _save_user_templates(self, templates: List[Dict[str, Any]]):
        """
        Save user templates to file.

        Args:
            templates: List of template dictionaries
        """
        try:
            with open(self.user_file, 'w', encoding='utf-8') as f:
                json.dump({"templates": templates}, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(templates)} user templates")
        except Exception as e:
            logger.error(f"Failed to save user templates: {e}")
            raise

    def list_templates(self) -> List[Dict[str, Any]]:
        """
        Get all templates (builtin + user).

        Returns:
            List of all template dictionaries
        """
        return self.builtin_templates + self.user_templates

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific template by ID.

        Args:
            template_id: Template ID to search for

        Returns:
            Template dictionary if found, None otherwise
        """
        all_templates = self.list_templates()
        for template in all_templates:
            if template.get("id") == template_id:
                return template
        return None

    def save_template(
        self,
        name: str,
        description: str,
        sort_keys: List[List[str]]
    ) -> str:
        """
        Save a new user template.

        Args:
            name: Template name
            description: Template description
            sort_keys: List of [field, direction] pairs

        Returns:
            Template ID of the newly created template
        """
        # Generate unique ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        template_id = f"user_{timestamp}"

        # Create template dictionary
        new_template = {
            "id": template_id,
            "name": name,
            "description": description,
            "sort_keys": sort_keys,
            "created_at": datetime.now().isoformat(),
            "is_builtin": False
        }

        # Validate template
        if not self.validate_template(new_template):
            raise ValueError("Invalid template structure")

        # Add to user templates
        self.user_templates.append(new_template)

        # Save to file
        self._save_user_templates(self.user_templates)

        logger.info(f"Created new user template: {template_id} - {name}")
        return template_id

    def delete_template(self, template_id: str) -> bool:
        """
        Delete a user template (builtin templates cannot be deleted).

        Args:
            template_id: Template ID to delete

        Returns:
            True if deleted successfully, False otherwise
        """
        # Check if template is builtin
        for template in self.builtin_templates:
            if template.get("id") == template_id:
                logger.warning(f"Cannot delete builtin template: {template_id}")
                return False

        # Find and remove from user templates
        for i, template in enumerate(self.user_templates):
            if template.get("id") == template_id:
                removed = self.user_templates.pop(i)
                self._save_user_templates(self.user_templates)
                logger.info(f"Deleted user template: {template_id}")
                return True

        logger.warning(f"Template not found: {template_id}")
        return False

    def validate_template(self, template: Dict[str, Any]) -> bool:
        """
        Validate template structure.

        Args:
            template: Template dictionary to validate

        Returns:
            True if valid, False otherwise
        """
        required_fields = ["id", "name", "description", "sort_keys", "is_builtin"]

        # Check required fields
        for field in required_fields:
            if field not in template:
                logger.error(f"Missing required field: {field}")
                return False

        # Validate sort_keys structure
        sort_keys = template.get("sort_keys")
        if not isinstance(sort_keys, list):
            logger.error("sort_keys must be a list")
            return False

        for key in sort_keys:
            if not isinstance(key, list) or len(key) != 2:
                logger.error(f"Invalid sort_key format: {key}")
                return False

        return True
