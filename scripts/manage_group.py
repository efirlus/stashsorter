"""
Manage existing groups - remove played scenes, re-sort, etc.

This script provides utilities to manage groups:
1. Remove scenes that have been played
2. Re-sort scenes in a group based on stored sorting rules
"""

import sys
import os
import re

# Add parent directory to path to import from lib
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import List, Tuple
from lib.config import Config
from lib.logger import get_logger
from lib.stash_client import StashClient
from lib.validators import validate_group_id, ValidationError
from lib.ui_helpers import (
    select_from_menu, confirm, input_text,
    display_progress, print_header, print_section,
    print_error, print_warning, print_success, print_info, display_table
)
from lib.sorters import custom_sort, get_available_sort_fields


logger = get_logger(__name__)


def remove_played_scenes(client: StashClient, config: Config) -> None:
    """
    Remove scenes with play_count > 0 from a group.

    Args:
        client: StashClient instance
        config: Config instance
    """
    print_header("Remove Played Scenes")
    print_info("Remove scenes with play_count >= 1 from the group.")

    # Input group ID
    group_id = input_text("Enter group ID")
    if not group_id:
        print_warning("No group ID provided.")
        return

    try:
        validate_group_id(group_id)
    except ValidationError as e:
        print_error(f"Invalid group ID: {e}")
        return

    # Fetch group info
    print_section("Fetching group info...")
    try:
        group = client.get_group(group_id)
        if not group:
            print_error(f"Group not found (ID: {group_id})")
            return

        group_name = group.get("name", "No name")
        print_success(f"Group found: {group_name}")
    except Exception as e:
        print_error(f"Failed to fetch group: {e}")
        logger.exception("Error fetching group")
        return

    # Fetch scenes in group
    print_section("Fetching scenes in group...")
    try:
        scenes = client.get_group_scenes(group_id)
        if not scenes:
            print_warning("No scenes in group.")
            return

        print_info(f"Found {len(scenes)} scenes total.")
    except Exception as e:
        print_error(f"Failed to fetch scenes: {e}")
        logger.exception("Error fetching group scenes")
        return

    # Filter scenes with play_count > 0
    played_scenes = [s for s in scenes if s.get("play_count", 0) > 0]

    if not played_scenes:
        print_success("No played scenes found. Nothing to remove.")
        return

    # Display scenes to be removed
    print_section(f"Scenes to Remove ({len(played_scenes)} scenes)")

    # Display as table
    headers = ["ID", "Title", "Play Count"]
    rows = []
    for scene in played_scenes[:20]:  # Show max 20
        scene_id = scene.get("id", "N/A")
        title = scene.get("title", "No title")
        play_count = scene.get("play_count", 0)
        rows.append([scene_id, title, str(play_count)])

    display_table(headers, rows)

    if len(played_scenes) > 20:
        print_info(f"... and {len(played_scenes) - 20} more.")

    # Confirmation prompt
    if not confirm(f"Remove {len(played_scenes)} scenes from group?", default=False):
        print_warning("Cancelled by user.")
        return

    # Remove scenes
    print_section("Removing scenes...")
    success_count = 0
    error_count = 0

    for i, scene in enumerate(played_scenes):
        scene_id = scene.get("id")
        scene_title = scene.get("title", "No title")

        try:
            client.remove_scene_from_group(scene_id, group_id)
            success_count += 1
            display_progress(i + 1, len(played_scenes), f"Removing: {scene_title}")
        except Exception as e:
            error_count += 1
            logger.error(f"Failed to remove scene {scene_id} from group: {e}")
            print_error(f"Failed to remove scene ({scene_id}): {e}")

    # Completion message
    print_header("Complete!")
    print_success(f"Success: {success_count} scenes, Failed: {error_count} scenes")

    remaining_count = len(scenes) - success_count
    print_info(f"Scenes remaining in group: {remaining_count}")

    if config.dry_run:
        print_warning("DRY_RUN mode - No actual changes made.")


def re_sort_group(client: StashClient, config: Config) -> None:
    """
    Re-sort scenes in a group based on sorting rules in group description.

    Args:
        client: StashClient instance
        config: Config instance
    """
    print_header("Re-sort Group")
    print_info("Re-sort scenes based on sorting rules stored in group description.")

    # Input group ID
    group_id = input_text("Enter group ID")
    if not group_id:
        print_warning("No group ID provided.")
        return

    try:
        validate_group_id(group_id)
    except ValidationError as e:
        print_error(f"Invalid group ID: {e}")
        return

    # Fetch group info
    print_section("Fetching group info...")
    try:
        group = client.get_group(group_id)
        if not group:
            print_error(f"Group not found (ID: {group_id})")
            return

        group_name = group.get("name", "No name")
        group_synopsis = group.get("synopsis", "")
        print_success(f"Group found: {group_name}")
    except Exception as e:
        print_error(f"Failed to fetch group: {e}")
        logger.exception("Error fetching group")
        return

    # Parse sorting rules from group description
    print_section("Parsing sorting rules...")
    sort_keys = _parse_sort_rules_from_description(group_synopsis)

    if not sort_keys:
        print_error("Could not find sorting rules in group description.")
        print_info("Expected format: 'Sort: field1 (direction1), field2 (direction2), ...'")
        print_info(f"Current description: {group_synopsis[:100]}...")

        # Manually input sorting rules
        if confirm("Manually input sorting rules?", default=True):
            sort_keys = _manual_input_sort_keys()
            if not sort_keys:
                print_warning("No sorting rules provided.")
                return
        else:
            return

    # Display sorting rules
    print_section("Sorting Rules")
    for i, (field, direction) in enumerate(sort_keys, start=1):
        print(f"  {i}. {field} ({direction})")

    # Fetch scenes in group
    print_section("Fetching scenes in group...")
    try:
        scenes = client.get_group_scenes(group_id)
        if not scenes:
            print_warning("No scenes in group.")
            return

        print_info(f"Found {len(scenes)} scenes total.")
    except Exception as e:
        print_error(f"Failed to fetch scenes: {e}")
        logger.exception("Error fetching group scenes")
        return

    # Apply sorting
    print_section("Sorting scenes...")
    try:
        sorted_scenes = custom_sort(scenes, sort_keys)
        print_success(f"Sorting complete ({len(sorted_scenes)} scenes)")
    except Exception as e:
        print_error(f"Sorting failed: {e}")
        logger.exception("Error during sorting")
        return

    # Confirmation prompt
    if not confirm("Update group with sorted order?", default=True):
        print_warning("Cancelled by user.")
        return

    # Update scene order
    print_section("Updating scene order...")
    print_info("Removing all existing scenes and re-adding in sorted order.")

    # 1. Remove all existing scenes
    print_info("Removing existing scenes...")
    remove_count = 0
    for scene in scenes:
        scene_id = scene.get("id")
        try:
            client.remove_scene_from_group(scene_id, group_id)
            remove_count += 1
        except Exception as e:
            logger.error(f"Failed to remove scene {scene_id}: {e}")

    print_success(f"Removed {remove_count} scenes")

    # 2. Re-add in sorted order
    print_info("Adding scenes in sorted order...")
    success_count = 0
    error_count = 0

    for index, scene in enumerate(sorted_scenes):
        scene_id = scene.get("id")
        scene_title = scene.get("title", "No title")

        try:
            client.add_scene_to_group(scene_id, group_id, index)
            success_count += 1
            display_progress(index + 1, len(sorted_scenes), f"Adding: {scene_title}")
        except Exception as e:
            error_count += 1
            logger.error(f"Failed to add scene {scene_id} to group: {e}")
            print_error(f"Failed to add scene ({scene_id}): {e}")

    # Completion message
    print_header("Complete!")
    print_success(f"Success: {success_count} scenes, Failed: {error_count} scenes")

    if config.dry_run:
        print_warning("DRY_RUN mode - No actual changes made.")


def _parse_sort_rules_from_description(description: str) -> List[Tuple[str, str]]:
    """
    Parse sorting rules from group description.

    Expected format: "Sort: field1 (direction1), field2 (direction2), ..."

    Args:
        description: Group description text

    Returns:
        List of (field, direction) tuples, or empty list if parsing fails
    """
    if not description:
        return []

    # Find sort rules pattern
    pattern = r"Sort:\s*(.+?)(?:\n|$)"
    match = re.search(pattern, description)

    if not match:
        return []

    sort_string = match.group(1).strip()

    # Parse each sort key: "field (direction)"
    sort_keys = []
    parts = sort_string.split(",")

    for part in parts:
        part = part.strip()
        # Parse "field (direction)" format
        key_match = re.match(r"(\w+)\s*\((\w+)\)", part)
        if key_match:
            field = key_match.group(1)
            direction = key_match.group(2)
            sort_keys.append((field, direction))

    return sort_keys


def _manual_input_sort_keys() -> List[Tuple[str, str]]:
    """
    Manually input sort keys from user.

    Returns:
        List of (field, direction) tuples
    """
    print_section("Manual Sort Rules Input")
    print_info("Please enter sorting rules.")

    sort_keys = []
    available_fields = get_available_sort_fields()

    while True:
        # Select field
        remaining_fields = [f for f in available_fields if f not in [k[0] for k in sort_keys]]

        if not remaining_fields:
            print_warning("All sort fields have been used.")
            break

        field_options = remaining_fields + ["Done Adding Sort Rules"]
        choice = select_from_menu("Select sort field", field_options, allow_back=True)

        if choice == -1:
            return []

        if choice == len(remaining_fields):
            if len(sort_keys) == 0:
                print_warning("At least one sort criterion should be added.")
                continue
            break

        selected_field = remaining_fields[choice]

        # Select sort direction
        direction_options = ["Ascending (asc)", "Descending (desc)", "Random (random)"]
        direction_values = ["asc", "desc", "random"]

        direction_choice = select_from_menu(
            f"Select sort direction for '{selected_field}'",
            direction_options,
            allow_back=True
        )

        if direction_choice == -1:
            continue

        direction = direction_values[direction_choice]
        sort_keys.append((selected_field, direction))

        print_success(f"Sort criterion added: {selected_field} ({direction})")

        if not confirm("Add additional sort criteria?", default=False):
            break

    return sort_keys


def main():
    """Main entry point."""
    try:
        print_header("Group Management")

        # Load config
        config = Config()
        logger.info(f"Stash URL: {config.stash_url}")
        logger.info(f"DRY_RUN: {config.dry_run}")

        # Initialize StashClient
        client = StashClient(config.stash_url, config.stash_api_key)

        while True:
            # Feature selection menu
            print_header("Group Management")

            menu_options = [
                "Remove Played Scenes",
                "Re-sort Group",
                "Exit"
            ]

            choice = select_from_menu("Select a function", menu_options, allow_back=False)

            if choice == 0:
                # Remove played scenes
                remove_played_scenes(client, config)
            elif choice == 1:
                # Re-sort group
                re_sort_group(client, config)
            elif choice == 2:
                # Exit
                print_success("Exiting program.")
                break

            # Check if continue
            if not confirm("\nContinue with another task?", default=True):
                print_success("Exiting program.")
                break

    except KeyboardInterrupt:
        print_warning("\nCancelled by user.")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error occurred: {e}")
        logger.exception("Unexpected error in main()")
        sys.exit(1)


if __name__ == "__main__":
    main()
