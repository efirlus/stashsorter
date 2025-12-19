"""
Create a sorted group from scenes matching specified filters.

This script provides an interactive workflow to:
1. Build scene filters (rating, path, tags, etc.)
2. Define sorting rules (multi-key sorting with random support)
3. Create a group with sorted scenes
"""

import sys
import os

# Add parent directory to path to import from lib
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import Dict, List, Tuple, Any
from lib.config import Config
from lib.logger import get_logger
from lib.stash_client import StashClient
from lib.ui_helpers import (
    select_from_menu, confirm, input_text, input_number,
    display_summary, display_progress, print_header, print_section,
    print_error, print_warning, print_success, print_info
)
from lib.sorters import custom_sort, get_available_sort_fields


logger = get_logger(__name__)


def build_scene_filter() -> Dict[str, Any]:
    """
    Build a scene filter dictionary interactively.

    Returns:
        Scene filter dictionary compatible with StashApp GraphQL API

    Example:
        {
            "rating100": {"value": 80, "modifier": "GREATER_THAN"},
            "path": {"value": "/videos/", "modifier": "INCLUDES"}
        }
    """
    print_header("Scene Filter Setup")
    print_info("Configure conditions to filter scenes. You can add multiple criteria.")

    scene_filter = {}

    while True:
        print_section("Select Filter Type")

        filter_options = [
            "Rating Filter (rating100)",
            "Path Filter (path)",
            "Tags Filter (tags)",
            "Play Count Filter (play_count)",
            "Performers Filter (performers)",
            "Studio Filter (studio)",
            "Date Filter (date)",
            "Organized Status (organized)",
            "Done Adding Filters"
        ]

        choice = select_from_menu("Select a filter type", filter_options, allow_back=True)

        # Cancel or go back
        if choice == -1:
            if confirm("Cancel filter setup?", default=False):
                return {}
            continue

        # Done adding filters
        if choice == 8:
            if len(scene_filter) == 0:
                print_warning("At least one filter should be added.")
                if confirm("Search all scenes without filters?", default=False):
                    break
                continue
            break

        # Process each filter type
        if choice == 0:  # Rating filter
            _add_rating_filter(scene_filter)
        elif choice == 1:  # Path filter
            _add_path_filter(scene_filter)
        elif choice == 2:  # Tags filter
            _add_tags_filter(scene_filter)
        elif choice == 3:  # Play count filter
            _add_play_count_filter(scene_filter)
        elif choice == 4:  # Performers filter
            _add_performers_filter(scene_filter)
        elif choice == 5:  # Studio filter
            _add_studio_filter(scene_filter)
        elif choice == 6:  # Date filter
            _add_date_filter(scene_filter)
        elif choice == 7:  # Organized filter
            _add_organized_filter(scene_filter)

    # Display currently configured filters
    if scene_filter:
        print_section("Configured Filters")
        for field, criterion in scene_filter.items():
            if isinstance(criterion, bool):
                print(f"  - {field}: {criterion}")
            elif isinstance(criterion, dict):
                modifier = criterion.get("modifier", "N/A")
                value = criterion.get("value", "N/A")
                print(f"  - {field}: {modifier} {value}")

    return scene_filter


def _add_rating_filter(scene_filter: Dict[str, Any]) -> None:
    """Add rating filter to scene_filter."""
    print_section("Rating Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Equals (EQUALS)",
        "Not Equals (NOT_EQUALS)",
        "Greater Than (GREATER_THAN)",
        "Less Than (LESS_THAN)",
        "Is NULL (IS_NULL)",
        "Not NULL (NOT_NULL)"
    ]
    modifier_values = ["EQUALS", "NOT_EQUALS", "GREATER_THAN", "LESS_THAN", "IS_NULL", "NOT_NULL"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # IS_NULL, NOT_NULL don't need a value
    if modifier in ["IS_NULL", "NOT_NULL"]:
        scene_filter["rating100"] = {"modifier": modifier}
        print_success(f"Rating filter added: {modifier}")
        return

    # Enter rating value
    rating = input_number("Enter rating (0-100)", min_val=0, max_val=100)
    if rating is None:
        return

    scene_filter["rating100"] = {
        "value": rating,
        "modifier": modifier
    }
    print_success(f"Rating filter added: rating100 {modifier} {rating}")


def _add_path_filter(scene_filter: Dict[str, Any]) -> None:
    """Add path filter to scene_filter."""
    print_section("Path Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Includes (INCLUDES)",
        "Excludes (EXCLUDES)",
        "Equals (EQUALS)",
        "Not Equals (NOT_EQUALS)"
    ]
    modifier_values = ["INCLUDES", "EXCLUDES", "EQUALS", "NOT_EQUALS"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # Enter path
    path = input_text("Enter path (e.g., /videos/favorite/)")
    if not path:
        print_warning("No path provided.")
        return

    scene_filter["path"] = {
        "value": path,
        "modifier": modifier
    }
    print_success(f"Path filter added: path {modifier} '{path}'")


def _add_tags_filter(scene_filter: Dict[str, Any]) -> None:
    """Add tags filter to scene_filter."""
    print_section("Tags Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Includes All (INCLUDES_ALL)",
        "Includes Any (INCLUDES)",
        "Excludes (EXCLUDES)"
    ]
    modifier_values = ["INCLUDES_ALL", "INCLUDES", "EXCLUDES"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # Enter tag IDs
    print_info("Enter tag IDs separated by commas (e.g., 1,5,10)")
    tag_ids_str = input_text("Tag IDs")
    if not tag_ids_str:
        print_warning("No tag IDs provided.")
        return

    # Parse comma-separated IDs
    try:
        tag_ids = [tid.strip() for tid in tag_ids_str.split(",")]
        # Remove empty strings
        tag_ids = [tid for tid in tag_ids if tid]

        if not tag_ids:
            print_warning("No valid tag IDs.")
            return

        scene_filter["tags"] = {
            "value": tag_ids,
            "modifier": modifier
        }
        print_success(f"Tags filter added: tags {modifier} {tag_ids}")
    except Exception as e:
        print_error(f"Failed to parse tag IDs: {e}")


def _add_play_count_filter(scene_filter: Dict[str, Any]) -> None:
    """Add play_count filter to scene_filter."""
    print_section("Play Count Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Equals (EQUALS)",
        "Not Equals (NOT_EQUALS)",
        "Greater Than (GREATER_THAN)",
        "Less Than (LESS_THAN)"
    ]
    modifier_values = ["EQUALS", "NOT_EQUALS", "GREATER_THAN", "LESS_THAN"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # Enter play count
    play_count = input_number("Enter play count", min_val=0)
    if play_count is None:
        return

    scene_filter["play_count"] = {
        "value": play_count,
        "modifier": modifier
    }
    print_success(f"Play count filter added: play_count {modifier} {play_count}")


def _add_performers_filter(scene_filter: Dict[str, Any]) -> None:
    """Add performers filter to scene_filter."""
    print_section("Performers Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Includes All (INCLUDES_ALL)",
        "Includes Any (INCLUDES)",
        "Excludes (EXCLUDES)"
    ]
    modifier_values = ["INCLUDES_ALL", "INCLUDES", "EXCLUDES"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # Enter performer IDs
    print_info("Enter performer IDs separated by commas (e.g., 1,5,10)")
    performer_ids_str = input_text("Performer IDs")
    if not performer_ids_str:
        print_warning("No performer IDs provided.")
        return

    # Parse comma-separated IDs
    try:
        performer_ids = [pid.strip() for pid in performer_ids_str.split(",")]
        # Remove empty strings
        performer_ids = [pid for pid in performer_ids if pid]

        if not performer_ids:
            print_warning("No valid performer IDs.")
            return

        scene_filter["performers"] = {
            "value": performer_ids,
            "modifier": modifier
        }
        print_success(f"Performers filter added: performers {modifier} {performer_ids}")
    except Exception as e:
        print_error(f"Failed to parse performer IDs: {e}")


def _add_studio_filter(scene_filter: Dict[str, Any]) -> None:
    """Add studio filter to scene_filter."""
    print_section("Studio Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Equals (EQUALS)",
        "Not Equals (NOT_EQUALS)",
        "Is NULL (IS_NULL)",
        "Not NULL (NOT_NULL)"
    ]
    modifier_values = ["EQUALS", "NOT_EQUALS", "IS_NULL", "NOT_NULL"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # IS_NULL, NOT_NULL don't need a value
    if modifier in ["IS_NULL", "NOT_NULL"]:
        scene_filter["studio"] = {"modifier": modifier}
        print_success(f"Studio filter added: {modifier}")
        return

    # Enter studio ID
    studio_id = input_text("Enter studio ID")
    if not studio_id:
        print_warning("No studio ID provided.")
        return

    scene_filter["studios"] = {
        "value": [studio_id],
        "modifier": modifier
    }
    print_success(f"Studio filter added: studio {modifier} {studio_id}")


def _add_date_filter(scene_filter: Dict[str, Any]) -> None:
    """Add date filter to scene_filter."""
    print_section("Date Filter Setup")

    # Select comparison operator
    modifier_options = [
        "Equals (EQUALS)",
        "Not Equals (NOT_EQUALS)",
        "After (GREATER_THAN)",
        "Before (LESS_THAN)",
        "Is NULL (IS_NULL)",
        "Not NULL (NOT_NULL)"
    ]
    modifier_values = ["EQUALS", "NOT_EQUALS", "GREATER_THAN", "LESS_THAN", "IS_NULL", "NOT_NULL"]

    modifier_choice = select_from_menu("Select comparison operator", modifier_options, allow_back=True)
    if modifier_choice == -1:
        return

    modifier = modifier_values[modifier_choice]

    # IS_NULL, NOT_NULL don't need a value
    if modifier in ["IS_NULL", "NOT_NULL"]:
        scene_filter["date"] = {"modifier": modifier}
        print_success(f"Date filter added: {modifier}")
        return

    # Enter date
    print_info("Enter date in YYYY-MM-DD format (e.g., 2024-01-01)")
    date = input_text("Date")
    if not date:
        print_warning("No date provided.")
        return

    scene_filter["date"] = {
        "value": date,
        "modifier": modifier
    }
    print_success(f"Date filter added: date {modifier} '{date}'")


def _add_organized_filter(scene_filter: Dict[str, Any]) -> None:
    """Add organized filter to scene_filter."""
    print_section("Organized Status Setup")

    organized = confirm("Search only organized scenes? (No = search only unorganized)", default=True)

    scene_filter["organized"] = organized
    print_success(f"Organized filter added: organized = {organized}")


def build_sort_keys() -> List[Tuple[str, str]]:
    """
    Build a list of sort keys interactively.

    Returns:
        List of (field, direction) tuples

    Example:
        [("rating100", "desc"), ("date", "asc")]
    """
    print_header("Sort Rules Setup")
    print_info("Configure sorting criteria for scenes. You can add multiple sort keys.")
    print_info("The first criterion has the highest priority, followed by subsequent criteria.")

    sort_keys = []
    available_fields = get_available_sort_fields()
    used_fields = set()

    while True:
        print_section(f"Add Sort Criteria (current: {len(sort_keys)})")

        # Show only available fields
        remaining_fields = [f for f in available_fields if f not in used_fields]

        if not remaining_fields:
            print_warning("All sort fields have been used.")
            break

        # Create field selection menu
        field_options = []
        for field in remaining_fields:
            # Convert field name to readable format
            display_name = _get_field_display_name(field)
            field_options.append(f"{field} - {display_name}")

        # Done adding sorts option
        field_options.append("Done Adding Sort Criteria")

        choice = select_from_menu("Select sort field", field_options, allow_back=True)

        # Cancel or go back
        if choice == -1:
            if confirm("Cancel sort setup?", default=False):
                return []
            continue

        # Done adding sorts
        if choice == len(remaining_fields):
            if len(sort_keys) == 0:
                print_warning("At least one sort criterion should be added.")
                continue
            break

        # Selected field
        selected_field = remaining_fields[choice]

        # Select sort direction
        direction_options = [
            "Ascending (asc) - Smallest first",
            "Descending (desc) - Largest first",
            "Random (random) - Random shuffle",
            "Interleaved (interleaved) - Groups randomly interleaved, sorted within groups"
        ]
        direction_values = ["asc", "desc", "random", "interleaved"]

        direction_choice = select_from_menu(
            f"Select sort direction for '{selected_field}'",
            direction_options,
            allow_back=True
        )

        if direction_choice == -1:
            continue

        direction = direction_values[direction_choice]

        # Add to sort_keys
        sort_keys.append((selected_field, direction))
        used_fields.add(selected_field)

        print_success(f"Sort criterion added: {selected_field} ({direction})")

        # Check if continue (show explanation for random/interleaved)
        if direction == "random":
            print_info("Random sort added. Scenes with the same field value will be randomly shuffled.")
            if not confirm("Add additional sort criteria?", default=False):
                break
        elif direction == "interleaved":
            print_info("Interleaved sort added. Groups will be randomly shuffled, but within each group the next sort criteria will be maintained.")
            print_info("Example: folder3/a.mp4, folder1/a.mp4, folder2/a.mp4, folder1/b.mp4, folder2/b.mp4 ...")
            if not confirm("Add additional sort criteria?", default=True):
                break

    # Display configured sort rules
    if sort_keys:
        print_section("Configured Sort Rules")
        for i, (field, direction) in enumerate(sort_keys, start=1):
            print(f"  {i}. {field} ({direction})")

    return sort_keys


def _get_field_display_name(field: str) -> str:
    """
    Get a human-readable display name for a sort field.

    Args:
        field: Field name

    Returns:
        Display name in English
    """
    field_names = {
        "title": "Title",
        "date": "Date",
        "rating100": "Rating",
        "play_count": "Play Count",
        "play_duration": "Play Duration",
        "last_played_at": "Last Played At",
        "o_counter": "O Counter",
        "created_at": "Created At",
        "updated_at": "Updated At",
        "filesize": "File Size",
        "duration": "Duration",
        "framerate": "Frame Rate",
        "bitrate": "Bit Rate",
        "random": "Random",
        "path": "Path",
        "organized": "Organized",
        "performer_count": "Performer Count",
        "tag_count": "Tag Count",
        "scene_count": "Scene Count"
    }
    return field_names.get(field, field)


def main():
    """Main entry point."""
    try:
        print_header("Create Sorted Group")

        # Load config
        config = Config()
        logger.info(f"Stash URL: {config.stash_url}")
        logger.info(f"DRY_RUN: {config.dry_run}")

        # Initialize StashClient
        client = StashClient(config.stash_url, config.stash_api_key)

        # Phase 1: Filter input
        scene_filter = build_scene_filter()

        if not scene_filter:
            print_warning("No filter configured. Exiting.")
            return

        # Phase 2: Sort rules input
        sort_keys = build_sort_keys()

        if not sort_keys:
            print_warning("No sort rules configured. Exiting.")
            return

        # Phase 3: Group name input
        print_section("Enter Group Information")
        group_name = input_text("Enter group name", default="Sorted Group")
        if not group_name:
            print_warning("No group name provided. Exiting.")
            return

        # Phase 4: Summary display and confirmation
        print_header("Configuration Summary")

        # Filter summary
        filter_summary = []
        for field, criterion in scene_filter.items():
            if isinstance(criterion, bool):
                filter_summary.append(f"{field}: {criterion}")
            elif isinstance(criterion, dict):
                modifier = criterion.get("modifier", "N/A")
                value = criterion.get("value", "N/A")
                filter_summary.append(f"{field} {modifier} {value}")

        # Sort rules summary
        sort_summary = []
        for field, direction in sort_keys:
            display_name = _get_field_display_name(field)
            sort_summary.append(f"{field} ({display_name}) - {direction}")

        summary_items = {
            "Group Name": group_name,
            "Filter Criteria": "\n    ".join(filter_summary) if filter_summary else "None",
            "Sort Rules": "\n    ".join(sort_summary),
            "DRY_RUN Mode": "Yes" if config.dry_run else "No"
        }

        display_summary("Final Confirmation", summary_items)

        if not confirm("Create group with these settings?", default=True):
            print_warning("Cancelled by user.")
            return

        # Phase 5: Search scenes
        print_section("Searching scenes...")
        logger.info(f"Searching scenes with filter: {scene_filter}")

        scenes_result = client.find_scenes(scene_filter)
        scenes = scenes_result.get("scenes", [])

        if not scenes:
            print_error("No scenes found matching criteria.")
            return

        print_success(f"Found {len(scenes)} scenes total.")

        # Phase 6: Sort
        print_section("Sorting scenes...")
        logger.info(f"Sorting scenes with keys: {sort_keys}")

        try:
            sorted_scenes = custom_sort(scenes, sort_keys)
            print_success(f"Sorting complete ({len(sorted_scenes)} scenes)")
        except Exception as e:
            print_error(f"Sorting failed: {e}")
            logger.exception("Error during sorting")
            return

        # Phase 7: Create group
        print_section("Creating group...")

        # Generate group description (including sort rules)
        sort_description = ", ".join([f"{field} ({direction})" for field, direction in sort_keys])
        group_description = f"Sort: {sort_description}\n\nAutomatically generated group."

        try:
            group_id = client.create_group(group_name, group_description)
            print_success(f"Group created (ID: {group_id})")
        except Exception as e:
            print_error(f"Group creation failed: {e}")
            logger.exception("Error creating group")
            return

        # Phase 8: Add scenes to group
        print_section("Adding scenes to group...")

        total_scenes = len(sorted_scenes)
        success_count = 0
        error_count = 0

        for index, scene in enumerate(sorted_scenes):
            scene_id = scene.get("id")
            scene_title = scene.get("title", "No title")

            try:
                client.add_scene_to_group(scene_id, group_id, index)
                success_count += 1
                display_progress(index + 1, total_scenes, f"Adding: {scene_title}")
            except Exception as e:
                error_count += 1
                logger.error(f"Failed to add scene {scene_id} to group: {e}")
                print_error(f"Failed to add scene ({scene_id}): {e}")

        # Completion message
        print_header("Complete!")
        print_success(f"Success: {success_count} scenes, Failed: {error_count} scenes")

        if config.dry_run:
            print_warning("DRY_RUN mode - No actual changes made.")

        print_success("Script execution complete!")

    except KeyboardInterrupt:
        print_warning("\nCancelled by user.")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error occurred: {e}")
        logger.exception("Unexpected error in main()")
        sys.exit(1)


if __name__ == "__main__":
    main()
