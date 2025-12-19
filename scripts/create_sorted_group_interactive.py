#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create sorted group - Integrated interactive workflow

Workflow:
1. Filter setup (detailed)
2. Fetch scenes and save to cache
3. Sort method selection (template/custom)
4. Preview results
5. Confirm and create group (with option to re-sort)
"""

import sys
import os
import json
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import Dict, List, Tuple, Any
from lib.config import Config
from lib.logger import get_logger
from lib.stash_client import StashClient
from lib.ui_helpers import (
    select_from_menu, confirm, input_text,
    display_summary, display_progress, print_header, print_section,
    print_error, print_warning, print_success, print_info
)
from lib.sorters import custom_sort, get_nested_value

# Import existing modules for reuse
from scripts.create_sorted_group import build_scene_filter
from lib.template_manager import TemplateManager


logger = get_logger(__name__)

# Cache directory
CACHE_DIR = Path(__file__).parent.parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)


def save_scenes_to_file(scenes: List[Dict], filepath: str):
    """Save scenes to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(scenes, f, ensure_ascii=False, indent=2)
        print_success(f"Scene data saved: {filepath}")
        return True
    except Exception as e:
        print_error(f"Failed to save file: {e}")
        logger.exception("Failed to save scenes")
        return False


def preview_sorted_scenes(scenes: List[Dict], num_preview: int = 50):
    """Preview sorted scenes with detailed analysis"""
    print_header("Sorting Result Preview")

    total = len(scenes)
    preview_count = min(num_preview, total)

    print_info(f"Showing first {preview_count} of {total} total scenes.\n")

    # Display scenes
    print("Order | Directory               | Filename")
    print("-" * 120)

    for i, scene in enumerate(scenes[:preview_count], 1):
        # Get file info
        files = scene.get('files', [])
        if files:
            file_path = files[0].get('path', '')
            basename = files[0].get('basename', '')
            parent_folder = files[0].get('parent_folder', {})
            folder_path = parent_folder.get('path', '') if parent_folder else ''

            # Extract directory name
            if folder_path:
                dir_name = folder_path.split('/')[-1] if '/' in folder_path else folder_path.split('\\')[-1] if '\\' in folder_path else folder_path
            else:
                dir_name = "(root)"

            # Truncate if too long
            display_name = basename if len(basename) <= 70 else basename[:67] + "..."
            dir_display = dir_name if len(dir_name) <= 20 else dir_name[:17] + "..."
        else:
            dir_display = "(no files)"
            display_name = scene.get("title", "(no title)")

        print(f"{i:5d} | {dir_display:23s} | {display_name}")

    if total > preview_count:
        print(f"\n... and {total - preview_count} more scenes")

    # Directory distribution
    print("\n" + "=" * 120)
    print_section("Directory Distribution")

    dir_counts = {}
    for scene in scenes:
        path = get_nested_value(scene, "files.0.parent_folder.path")
        if path:
            dir_name = path.split('/')[-1] if '/' in path else path.split('\\')[-1] if '\\' in path else path
        else:
            dir_name = "(no folder)"

        dir_counts[dir_name] = dir_counts.get(dir_name, 0) + 1

    print(f"Total {len(dir_counts)} directories:")
    for dir_name, count in sorted(dir_counts.items(), key=lambda x: x[1], reverse=True)[:15]:
        bar = "█" * min(int(count / max(dir_counts.values()) * 40), 40)
        print(f"  {dir_name:30s} | {count:5d} scenes {bar}")

    if len(dir_counts) > 15:
        print(f"  ... and {len(dir_counts) - 15} more directories")

    # Directory transition pattern
    print("\n" + "=" * 120)
    print_section("Directory Transition Pattern (First 30)")

    dir_sequence = []
    for scene in scenes[:30]:
        path = get_nested_value(scene, "files.0.parent_folder.path")
        if path:
            dir_name = path.split('/')[-1] if '/' in path else path.split('\\')[-1] if '\\' in path else path
        else:
            dir_name = "(no folder)"
        dir_sequence.append(dir_name)

    transitions = sum(1 for i in range(1, len(dir_sequence)) if dir_sequence[i] != dir_sequence[i-1])

    # Display pattern
    for i in range(0, len(dir_sequence), 10):
        chunk = dir_sequence[i:i+10]
        print(f"  {i+1:2d}-{i+len(chunk):2d}: {' → '.join(chunk)}")

    print(f"\nDirectory transitions: {transitions} times")
    print("=" * 120)


def select_sort_method():
    """Select sorting method (template or custom)"""
    print_header("Select Sorting Method")

    choice = select_from_menu(
        "How would you like to sort?",
        [
            "Use Template - Predefined sorting patterns",
            "Custom Sort - Manually configure sorting options"
        ],
        allow_back=True
    )

    return choice


def select_template(template_manager: TemplateManager):
    """Select from available templates"""
    print_header("Select Sorting Template")

    templates = template_manager.list_templates()
    if not templates:
        print_error("No templates available.")
        return None, None, None

    options = []
    for template in templates:
        prefix = "[Built-in]" if template.get("is_builtin") else "[Custom]"
        options.append(f"{prefix} {template['name']}")

    # Show details
    print_section("Available Templates")
    for i, template in enumerate(templates, 1):
        prefix = "[Built-in]" if template.get("is_builtin") else "[Custom]"
        print(f"\n{i}. {prefix} {template['name']}")
        if "description" in template:
            print(f"   Description: {template['description']}")
        print(f"   Sort: ", end="")
        for field, direction in template['sort_keys']:
            print(f"{field}({direction}) ", end="")
        print()

    print()
    choice = select_from_menu("Select a template", options, allow_back=True)

    if choice == -1:
        return None, None, None

    selected = templates[choice]
    return selected["name"], selected["sort_keys"], selected["id"]


def main():
    """Main entry point"""
    try:
        print_header("Create Sorted Group (Integrated Workflow)")

        # Config & Client
        config = Config()
        client = StashClient(config.stash_url, config.stash_api_key)
        template_manager = TemplateManager()

        # ========================================
        # PHASE 1: Filter Setup & Scene Query
        # ========================================
        print_header("Phase 1: Filter Setup and Scene Query")

        # Build filter (use existing detailed filter)
        scene_filter = build_scene_filter()
        if scene_filter is None:
            print_warning("Filter setup cancelled.")
            return

        # Fetch scenes
        print_section("Searching scenes...")
        scenes_result = client.find_scenes(scene_filter)
        scenes = scenes_result.get("scenes", [])

        if not scenes:
            print_error("No scenes found matching criteria.")
            return

        print_success(f"Found {len(scenes)} scenes!")

        # Save to cache
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        scenes_file = CACHE_DIR / f"scenes_{timestamp}.json"

        if not save_scenes_to_file(scenes, str(scenes_file)):
            print_warning("Failed to save scene data (continuing anyway)")

        # ========================================
        # PHASE 2: Sorting (repeatable)
        # ========================================
        sorted_scenes = None
        sort_name = None

        while True:
            print("\n")
            print_header("Phase 2: Select Sorting Method")

            # Select method
            method_choice = select_sort_method()

            if method_choice == -1:
                print_warning("Sorting cancelled")
                return

            template_id = None  # Track if using template

            if method_choice == 0:
                # Template
                sort_name, sort_keys, template_id = select_template(template_manager)
                if sort_name is None:
                    continue  # Back to method selection
            else:
                # Custom (import from create_sorted_group)
                from scripts.create_sorted_group import build_sort_keys
                sort_keys = build_sort_keys()
                if not sort_keys:
                    print_warning("No sort keys defined.")
                    continue
                sort_name = "Custom Sort"

            print_success(f"Selected: {sort_name}")

            # Apply sorting
            print_section("Sorting...")
            try:
                sorted_scenes = custom_sort(scenes, sort_keys)
                print_success(f"Sorting complete ({len(sorted_scenes)} scenes)")
            except Exception as e:
                print_error(f"Sorting failed: {e}")
                logger.exception("Sorting error")
                continue

            # Save sorted result
            sorted_file = CACHE_DIR / f"sorted_{timestamp}.json"
            save_scenes_to_file(sorted_scenes, str(sorted_file))

            # Ask to save as template (if custom sort)
            if method_choice == 1:  # Custom sort
                print("\n")
                print_section("Save Template")
                if confirm("Save current sort settings as a template?", default=False):
                    template_name = input_text("Enter template name")
                    if template_name:
                        template_desc = input_text("Enter template description (optional)", default="")
                        try:
                            new_id = template_manager.save_template(
                                template_name,
                                template_desc or "Custom sort template",
                                sort_keys
                            )
                            print_success(f"Template saved: {new_id}")
                        except Exception as e:
                            print_error(f"Failed to save template: {e}")
                            logger.exception("Failed to save template")

            # ========================================
            # PHASE 3: Preview & Confirmation
            # ========================================
            print("\n")
            preview_sorted_scenes(sorted_scenes, num_preview=50)

            print("\n")
            print_header("Next Step")

            action = select_from_menu(
                "What would you like to do?",
                [
                    "[y] Confirm - Proceed to group creation",
                    "[r] Re-sort - Change sorting method",
                    "[q] Cancel - Exit"
                ]
            )

            if action == 0:
                # Proceed
                break
            elif action == 1:
                # Re-sort
                print_info("Retrying sort.")
                continue
            else:
                # Cancel
                print_warning("Cancelled by user.")
                return

        # ========================================
        # PHASE 4: Group Creation
        # ========================================
        print_header("Phase 4: Group Creation")

        # Group name
        default_name = f"{sort_name} - {timestamp}"
        group_name = input_text("Group name", default=default_name)
        if not group_name:
            print_warning("No group name provided. Exiting.")
            return

        # Final confirmation
        summary = {
            "Group Name": group_name,
            "Sort Method": sort_name,
            "Total Scenes": f"{len(sorted_scenes)} scenes",
            "DRY_RUN": "Yes" if config.dry_run else "No"
        }
        display_summary("Final Confirmation", summary)

        if not confirm("Create this group?", default=True):
            print_warning("Cancelled.")
            return

        # Create group
        print_section("Creating group...")
        group_description = f"Sort: {sort_name}\nCreated: {timestamp}"

        try:
            group_id = client.create_group(group_name, group_description)
            print_success(f"Group created (ID: {group_id})")
        except Exception as e:
            print_error(f"Group creation failed: {e}")
            logger.exception("Group creation error")
            return

        # Add scenes
        print_section("Adding scenes...")

        success_count = 0
        error_count = 0

        for index, scene in enumerate(sorted_scenes):
            scene_id = scene.get("id")
            title = scene.get("title", "No title")

            try:
                client.add_scene_to_group(scene_id, group_id, index)
                success_count += 1
                display_progress(index + 1, len(sorted_scenes), f"{title[:40]}")
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to add scene {scene_id}: {e}")

        # Done
        print_header("Complete!")
        print_success(f"Success: {success_count} scenes, Failed: {error_count} scenes")

        if config.dry_run:
            print_warning("DRY_RUN mode - No actual changes made")

        print_info(f"\nCache files:")
        print_info(f"  - Original: {scenes_file}")
        print_info(f"  - Sorted: {sorted_file}")

        print_success("\n✅ Complete!")

    except KeyboardInterrupt:
        print_warning("\nCancelled by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error: {e}")
        logger.exception("Error in main")
        sys.exit(1)


if __name__ == "__main__":
    main()
