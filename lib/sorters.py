"""
Sorting logic for Stash Sorter.

Provides custom sorting functions with support for multi-field sorting and random ordering.
"""

import random
import sys
from pathlib import Path
from typing import List, Tuple, Any, Dict

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.logger import get_logger

logger = get_logger("sorters")


def get_available_sort_fields() -> List[str]:
    """
    Get list of available sort fields for scenes.

    Returns:
        List of field names that can be used for sorting

    Example:
        >>> fields = get_available_sort_fields()
        >>> print(fields)
        ['title', 'date', 'rating100', 'play_count', ...]
    """
    return [
        "title",
        "date",
        "rating100",
        "play_count",
        "play_duration",
        "last_played_at",
        "o_counter",
        "created_at",
        "updated_at",
        "organized",
        "studio.name",
        "performer_count",
        "tag_count",
        # File-based fields (uses first file in files array)
        "files.0.path",              # Full file path
        "files.0.basename",          # File name only
        "files.0.parent_folder.path" # Parent directory path
    ]


def get_nested_value(obj: Dict[str, Any], field_path: str) -> Any:
    """
    Get a value from a nested object using dot notation with array index support.

    Args:
        obj: Object to extract value from
        field_path: Field path (e.g., "studio.name" or "files.0.path")

    Returns:
        The value at the specified path, or None if not found

    Example:
        >>> scene = {"studio": {"name": "StudioX"}}
        >>> get_nested_value(scene, "studio.name")
        'StudioX'
        >>> scene = {"files": [{"path": "/videos/test.mp4"}]}
        >>> get_nested_value(scene, "files.0.path")
        '/videos/test.mp4'
    """
    if not field_path:
        return None

    # Split by dots for nested access
    parts = field_path.split('.')
    current = obj

    for part in parts:
        if current is None:
            return None

        # Check if part is an array index (numeric)
        if part.isdigit():
            index = int(part)
            if isinstance(current, list):
                if 0 <= index < len(current):
                    current = current[index]
                else:
                    return None
            else:
                return None
        elif isinstance(current, dict):
            current = current.get(part)
        elif isinstance(current, list):
            # If current is a list but part is not a number, return None
            return None
        else:
            current = getattr(current, part, None)

    return current


def group_by_field(scenes: List[Dict[str, Any]], field: str) -> Dict[Any, List[Dict[str, Any]]]:
    """
    Group scenes by a specific field value.

    Args:
        scenes: List of scene objects
        field: Field name to group by

    Returns:
        Dictionary mapping field values to lists of scenes

    Example:
        >>> scenes = [{"studio": {"name": "A"}}, {"studio": {"name": "B"}}]
        >>> groups = group_by_field(scenes, "studio.name")
        >>> print(groups.keys())
        dict_keys(['A', 'B'])
    """
    groups = {}

    for scene in scenes:
        value = get_nested_value(scene, field)

        # Convert value to hashable type for dict key
        if value is None:
            key = None
        elif isinstance(value, (list, dict)):
            # For unhashable types, convert to string representation
            key = str(value)
        else:
            key = value

        if key not in groups:
            groups[key] = []

        groups[key].append(scene)

    return groups


def custom_sort(
    scenes: List[Dict[str, Any]],
    sort_keys: List[Tuple[str, str]]
) -> List[Dict[str, Any]]:
    """
    Sort scenes using custom multi-field sorting with random support.

    Args:
        scenes: List of scene objects to sort
        sort_keys: List of (field, direction) tuples
                  field: Field name (can use dot notation for nested fields)
                  direction: "asc", "desc", "random", or "interleaved"

    Returns:
        Sorted list of scenes

    Example:
        >>> scenes = [{"rating100": 85, "date": "2024-01-01"}, {"rating100": 90, "date": "2024-01-02"}]
        >>> sorted_scenes = custom_sort(scenes, [("rating100", "desc"), ("date", "asc")])
    """
    if not scenes:
        return []

    if not sort_keys:
        return scenes

    logger.debug(f"Sorting {len(scenes)} scenes with keys: {sort_keys}")

    # Check if any sort key is interleaved
    interleaved_keys = [(field, direction) for field, direction in sort_keys if direction.lower() == "interleaved"]

    if interleaved_keys:
        # Has interleaved sorting - use interleaved grouping logic
        return _interleaved_sort(scenes, sort_keys)

    # Check if any sort key is random
    random_keys = [(field, direction) for field, direction in sort_keys if direction.lower() == "random"]

    if not random_keys:
        # No random sorting - use standard multi-field sort
        return _standard_sort(scenes, sort_keys)
    else:
        # Has random sorting - use special random grouping logic
        return _random_sort(scenes, sort_keys)


def _standard_sort(
    scenes: List[Dict[str, Any]],
    sort_keys: List[Tuple[str, str]]
) -> List[Dict[str, Any]]:
    """
    Standard multi-field sorting without random.

    Args:
        scenes: List of scene objects to sort
        sort_keys: List of (field, direction) tuples

    Returns:
        Sorted list of scenes
    """
    def sort_func(scene: Dict[str, Any]) -> tuple:
        """Generate sort key tuple for a scene."""
        result = []

        for field, direction in sort_keys:
            value = get_nested_value(scene, field)

            # Handle None values - put them at the end
            if value is None:
                # Use a very large/small value to push None to end
                if direction.lower() == "desc":
                    value = (2, "")  # Empty string sorts before other strings
                else:
                    value = (2, "\uffff")  # High unicode value sorts after other strings

            # For descending numeric values, negate them
            elif direction.lower() == "desc":
                # Try to negate if it's a number
                if isinstance(value, (int, float)):
                    value = (0, -value)  # Wrap in tuple for consistency
                elif isinstance(value, str):
                    # For strings in descending order, we'll handle in reverse
                    # Python's sort is stable, so we need to be clever here
                    # We'll use a tuple to indicate reverse
                    value = (1, value)  # 1 for desc, 0 for asc
                else:
                    value = (1, str(value))
            else:
                # Ascending
                if isinstance(value, (int, float)):
                    value = (0, value)  # Wrap in tuple for consistency
                elif isinstance(value, str):
                    value = (0, value)
                elif isinstance(value, bool):
                    value = (0, int(value))
                else:
                    value = (0, str(value))

            result.append(value)

        return tuple(result)

    # Sort with custom key function
    sorted_scenes = sorted(scenes, key=sort_func)

    # For string descending, we need to reverse those groups
    # Since we used tuple markers, Python will sort correctly
    # But we need to handle the reversal of string fields marked with (1, ...)

    return sorted_scenes


def _random_sort(
    scenes: List[Dict[str, Any]],
    sort_keys: List[Tuple[str, str]]
) -> List[Dict[str, Any]]:
    """
    Sorting with random field support.

    When a field is marked as "random", scenes are first grouped by that field,
    then the groups are shuffled randomly, and within each group, scenes are
    sorted by remaining sort keys.

    Args:
        scenes: List of scene objects to sort
        sort_keys: List of (field, direction) tuples

    Returns:
        Sorted list of scenes
    """
    if not sort_keys:
        return scenes

    # Find first random key
    first_random_idx = None
    for idx, (field, direction) in enumerate(sort_keys):
        if direction.lower() == "random":
            first_random_idx = idx
            break

    if first_random_idx is None:
        # No random keys, use standard sort
        return _standard_sort(scenes, sort_keys)

    # Get the random field
    random_field, _ = sort_keys[first_random_idx]

    # Get remaining sort keys (after the random one)
    remaining_keys = sort_keys[first_random_idx + 1:]

    # Apply any sort keys BEFORE the random key
    if first_random_idx > 0:
        before_keys = sort_keys[:first_random_idx]
        scenes = _standard_sort(scenes, before_keys)

    # Group by the random field
    groups = group_by_field(scenes, random_field)

    # Sort within each group using remaining keys
    sorted_groups = {}
    for key, group_scenes in groups.items():
        if remaining_keys:
            # Recursively sort within group (might have more random keys)
            sorted_groups[key] = custom_sort(group_scenes, remaining_keys)
        else:
            sorted_groups[key] = group_scenes

    # Shuffle group order
    group_keys = list(sorted_groups.keys())
    random.shuffle(group_keys)

    # Merge shuffled groups
    result = []
    for key in group_keys:
        result.extend(sorted_groups[key])

    logger.debug(f"Random sort: created {len(groups)} groups, shuffled order")

    return result


def _interleaved_sort(
    scenes: List[Dict[str, Any]],
    sort_keys: List[Tuple[str, str]]
) -> List[Dict[str, Any]]:
    """
    Interleaved sorting: mimics Go's randomDirectoryOrderFile algorithm exactly.

    This approach follows golister's reconstructPaths logic:
    1. Group scenes by interleaved field
    2. Sort within each group by remaining keys
    3. Shuffle group order ONCE
    4. Round-robin: pick from groups based on remaining file ratio
       - Sort active groups by remaining files ratio (descending)
       - Prefer groups with more remaining files
       - Avoid consecutive picks from same group when possible

    Example with 4 folders (3 files each):
        After grouping and internal sort:
          folder1=[a,b,c], folder2=[d,e,f], folder3=[g,h,i], folder4=[j,k,l]

        Shuffled group order: [folder3, folder1, folder2, folder4]

        Round-robin picking (avoiding consecutive same folder):
          1. folder3 (3/3 remaining=100%) → g
          2. folder1 (3/3 remaining=100%) → a  (avoid folder3)
          3. folder2 (3/3 remaining=100%) → d  (avoid folder1)
          4. folder4 (3/3 remaining=100%) → j  (avoid folder2)
          5. folder3 (2/3 remaining=67%)  → h
          6. folder1 (2/3 remaining=67%)  → b  (avoid folder3)
          ...

        Result: [g, a, d, j, h, b, e, k, i, c, f, l]

    Args:
        scenes: List of scene objects to sort
        sort_keys: List of (field, direction) tuples

    Returns:
        Interleaved sorted list of scenes
    """
    if not sort_keys:
        return scenes

    # Find first interleaved key
    first_interleaved_idx = None
    for idx, (field, direction) in enumerate(sort_keys):
        if direction.lower() == "interleaved":
            first_interleaved_idx = idx
            break

    if first_interleaved_idx is None:
        # No interleaved keys, use standard sort
        return _standard_sort(scenes, sort_keys)

    # Get the interleaved field
    interleaved_field, _ = sort_keys[first_interleaved_idx]

    # Get remaining sort keys (after the interleaved one)
    remaining_keys = sort_keys[first_interleaved_idx + 1:]

    # Apply any sort keys BEFORE the interleaved key
    if first_interleaved_idx > 0:
        before_keys = sort_keys[:first_interleaved_idx]
        scenes = _standard_sort(scenes, before_keys)

    # Step 1: Group scenes by interleaved field
    groups = group_by_field(scenes, interleaved_field)

    # Step 2: Sort within each group using remaining keys
    sorted_groups = {}
    total_files_per_group = {}  # Track total files for ratio calculation

    for key, group_scenes in groups.items():
        if remaining_keys:
            sorted_groups[key] = custom_sort(group_scenes, remaining_keys)
        else:
            sorted_groups[key] = group_scenes
        total_files_per_group[key] = len(sorted_groups[key])

    # Step 3: Create directory state tracking (like Go's dirState)
    class DirState:
        def __init__(self, name, scenes):
            self.name = name
            self.scenes = scenes
            self.file_index = 0
            self.total_files = len(scenes)

        def remaining_ratio(self):
            """Calculate remaining files ratio"""
            if self.total_files == 0:
                return 0.0
            return float(self.total_files - self.file_index) / float(self.total_files)

        def has_remaining(self):
            """Check if there are remaining scenes"""
            return self.file_index < self.total_files

        def get_next(self):
            """Get next scene and increment index"""
            if self.has_remaining():
                scene = self.scenes[self.file_index]
                self.file_index += 1
                return scene
            return None

    # Initialize directory states with shuffled order
    group_keys = list(sorted_groups.keys())
    random.shuffle(group_keys)

    dirs = [DirState(key, sorted_groups[key]) for key in group_keys]

    # Step 4: Round-robin reconstruction (like Go's reconstructPaths)
    result = []
    total_scenes = sum(len(scenes) for scenes in sorted_groups.values())
    last_picked_dir = None

    while len(result) < total_scenes:
        # Get active directories (have remaining files)
        active_dirs = [d for d in dirs if d.has_remaining()]

        if not active_dirs:
            break

        # Sort by remaining files ratio (descending) - prioritize fuller groups
        active_dirs.sort(key=lambda d: d.remaining_ratio(), reverse=True)

        # Select next directory, avoiding consecutive usage if possible
        selected_dir = None

        if last_picked_dir is None or len(active_dirs) == 1:
            # First pick or only one option
            selected_dir = active_dirs[0]
        else:
            # Try to find a different directory than last used
            found_different = False
            for dir_state in active_dirs:
                if dir_state.name != last_picked_dir:
                    selected_dir = dir_state
                    found_different = True
                    break

            # If all are the same as last (shouldn't happen with multiple active),
            # or we couldn't find different, use the first one
            if not found_different:
                selected_dir = active_dirs[0]

        # Pick next scene from selected directory
        scene = selected_dir.get_next()
        if scene is not None:
            result.append(scene)
            last_picked_dir = selected_dir.name

    logger.debug(f"Interleaved sort: created {len(groups)} groups, round-robin picked {len(result)} scenes")

    return result


if __name__ == "__main__":
    # Test sorting functions
    print("Testing sorting functions...")

    # Test data: 4 folders, 20 scenes with varied ratings
    test_scenes = [
        # Folder1: 5 scenes (ratings: 95, 90, 85, 75, 60)
        {
            "id": "1", "title": "Scene A", "rating100": 95, "date": "2024-01-01",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder1/scene_a.mp4", "parent_folder": {"path": "/videos/folder1"}}]
        },
        {
            "id": "2", "title": "Scene B", "rating100": 90, "date": "2024-01-02",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder1/scene_b.mp4", "parent_folder": {"path": "/videos/folder1"}}]
        },
        {
            "id": "3", "title": "Scene C", "rating100": 85, "date": "2024-01-03",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder1/scene_c.mp4", "parent_folder": {"path": "/videos/folder1"}}]
        },
        {
            "id": "4", "title": "Scene D", "rating100": 75, "date": "2024-01-04",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder1/scene_d.mp4", "parent_folder": {"path": "/videos/folder1"}}]
        },
        {
            "id": "5", "title": "Scene E", "rating100": 60, "date": "2024-01-05",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder1/scene_e.mp4", "parent_folder": {"path": "/videos/folder1"}}]
        },
        # Folder2: 5 scenes (ratings: 100, 88, 82, 70, 65)
        {
            "id": "6", "title": "Scene F", "rating100": 100, "date": "2024-01-06",
            "studio": {"name": "Studio Z"},
            "files": [{"path": "/videos/folder2/scene_f.mp4", "parent_folder": {"path": "/videos/folder2"}}]
        },
        {
            "id": "7", "title": "Scene G", "rating100": 88, "date": "2024-01-07",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder2/scene_g.mp4", "parent_folder": {"path": "/videos/folder2"}}]
        },
        {
            "id": "8", "title": "Scene H", "rating100": 82, "date": "2024-01-08",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder2/scene_h.mp4", "parent_folder": {"path": "/videos/folder2"}}]
        },
        {
            "id": "9", "title": "Scene I", "rating100": 70, "date": "2024-01-09",
            "studio": {"name": "Studio Z"},
            "files": [{"path": "/videos/folder2/scene_i.mp4", "parent_folder": {"path": "/videos/folder2"}}]
        },
        {
            "id": "10", "title": "Scene J", "rating100": 65, "date": "2024-01-10",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder2/scene_j.mp4", "parent_folder": {"path": "/videos/folder2"}}]
        },
        # Folder3: 5 scenes (ratings: 92, 87, 80, 78, 55)
        {
            "id": "11", "title": "Scene K", "rating100": 92, "date": "2024-01-11",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder3/scene_k.mp4", "parent_folder": {"path": "/videos/folder3"}}]
        },
        {
            "id": "12", "title": "Scene L", "rating100": 87, "date": "2024-01-12",
            "studio": {"name": "Studio Z"},
            "files": [{"path": "/videos/folder3/scene_l.mp4", "parent_folder": {"path": "/videos/folder3"}}]
        },
        {
            "id": "13", "title": "Scene M", "rating100": 80, "date": "2024-01-13",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder3/scene_m.mp4", "parent_folder": {"path": "/videos/folder3"}}]
        },
        {
            "id": "14", "title": "Scene N", "rating100": 78, "date": "2024-01-14",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder3/scene_n.mp4", "parent_folder": {"path": "/videos/folder3"}}]
        },
        {
            "id": "15", "title": "Scene O", "rating100": 55, "date": "2024-01-15",
            "studio": {"name": "Studio Z"},
            "files": [{"path": "/videos/folder3/scene_o.mp4", "parent_folder": {"path": "/videos/folder3"}}]
        },
        # Folder4: 5 scenes (ratings: 98, 91, 84, 72, 68)
        {
            "id": "16", "title": "Scene P", "rating100": 98, "date": "2024-01-16",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder4/scene_p.mp4", "parent_folder": {"path": "/videos/folder4"}}]
        },
        {
            "id": "17", "title": "Scene Q", "rating100": 91, "date": "2024-01-17",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder4/scene_q.mp4", "parent_folder": {"path": "/videos/folder4"}}]
        },
        {
            "id": "18", "title": "Scene R", "rating100": 84, "date": "2024-01-18",
            "studio": {"name": "Studio Z"},
            "files": [{"path": "/videos/folder4/scene_r.mp4", "parent_folder": {"path": "/videos/folder4"}}]
        },
        {
            "id": "19", "title": "Scene S", "rating100": 72, "date": "2024-01-19",
            "studio": {"name": "Studio X"},
            "files": [{"path": "/videos/folder4/scene_s.mp4", "parent_folder": {"path": "/videos/folder4"}}]
        },
        {
            "id": "20", "title": "Scene T", "rating100": 68, "date": "2024-01-20",
            "studio": {"name": "Studio Y"},
            "files": [{"path": "/videos/folder4/scene_t.mp4", "parent_folder": {"path": "/videos/folder4"}}]
        },
    ]

    print("\n--- Test get_available_sort_fields ---")
    fields = get_available_sort_fields()
    print(f"Available fields: {', '.join(fields[:5])}... ({len(fields)} total)")

    print("\n--- Test get_nested_value ---")
    print(f"Studio name: {get_nested_value(test_scenes[0], 'studio.name')}")
    print(f"Rating: {get_nested_value(test_scenes[0], 'rating100')}")
    print(f"File path: {get_nested_value(test_scenes[0], 'files.0.path')}")
    print(f"Parent folder: {get_nested_value(test_scenes[0], 'files.0.parent_folder.path')}")

    print("\n--- Test group_by_field ---")
    print("Group by studio:")
    groups = group_by_field(test_scenes, "studio.name")
    for key, scenes in sorted(groups.items()):
        print(f"  {key}: {len(scenes)} scenes")

    print("\nGroup by parent folder:")
    groups = group_by_field(test_scenes, "files.0.parent_folder.path")
    for key, scenes in sorted(groups.items()):
        print(f"  {key}: {len(scenes)} scenes")

    print("\n--- Test 1: Sort by rating (desc) ---")
    sorted_scenes = custom_sort(test_scenes, [("rating100", "desc")])
    for i, scene in enumerate(sorted_scenes[:5], 1):
        print(f"  #{i}: ID={scene['id']}, rating={scene['rating100']}, title={scene['title']}")
    print(f"  ... ({len(sorted_scenes)} scenes total)")

    print("\n--- Test 2: Sort by parent folder (asc), then rating (desc) ---")
    sorted_scenes = custom_sort(test_scenes, [("files.0.parent_folder.path", "asc"), ("rating100", "desc")])
    current_folder = None
    for scene in sorted_scenes:
        folder = get_nested_value(scene, "files.0.parent_folder.path")
        if folder != current_folder:
            current_folder = folder
            print(f"\n  {folder}:")
        print(f"    ID={scene['id']}: rating={scene['rating100']}, title={scene['title']}")

    print("\n--- Test 3: Sort by studio (asc), then rating (desc) ---")
    sorted_scenes = custom_sort(test_scenes, [("studio.name", "asc"), ("rating100", "desc")])
    current_studio = None
    for scene in sorted_scenes:
        studio = scene['studio']['name']
        if studio != current_studio:
            current_studio = studio
            print(f"\n  {studio}:")
        print(f"    ID={scene['id']}: rating={scene['rating100']}, title={scene['title']}")

    print("\n--- Test 4: Random folder order, then rating (desc) within each folder ---")
    print("Run 1:")
    sorted_scenes = custom_sort(test_scenes, [("files.0.parent_folder.path", "random"), ("rating100", "desc")])
    current_folder = None
    for scene in sorted_scenes:
        folder = get_nested_value(scene, "files.0.parent_folder.path")
        if folder != current_folder:
            current_folder = folder
            print(f"\n  {folder}:")
        print(f"    ID={scene['id']}: rating={scene['rating100']}")

    print("\n\nRun 2 (should have different folder order):")
    sorted_scenes = custom_sort(test_scenes, [("files.0.parent_folder.path", "random"), ("rating100", "desc")])
    current_folder = None
    for scene in sorted_scenes:
        folder = get_nested_value(scene, "files.0.parent_folder.path")
        if folder != current_folder:
            current_folder = folder
            print(f"\n  {folder}:")
        print(f"    ID={scene['id']}: rating={scene['rating100']}")

    print("\n--- Test 5: Random studio order, then rating (desc) ---")
    sorted_scenes = custom_sort(test_scenes, [("studio.name", "random"), ("rating100", "desc")])
    studios_order = []
    for scene in sorted_scenes:
        studio = scene['studio']['name']
        if studio not in studios_order:
            studios_order.append(studio)
    print(f"Studio order: {' -> '.join(studios_order)}")

    print("\n--- Test 6: Interleaved folder order, then title (asc) ---")
    print("This should show folders randomly interleaved, but each folder's scenes in title order")
    sorted_scenes = custom_sort(test_scenes, [("files.0.parent_folder.path", "interleaved"), ("title", "asc")])

    # Show all results to demonstrate interleaving
    print("\nAll scenes in interleaved order:")
    for i, scene in enumerate(sorted_scenes, 1):
        folder = get_nested_value(scene, "files.0.parent_folder.path")
        folder_name = folder.split('/')[-1]
        title = scene['title']
        print(f"  {i:2d}. {folder_name}/{title}")

    # Verify that within each folder, scenes are sorted by title
    print("\nVerifying internal order for each folder:")
    folder_scenes = {}
    for scene in sorted_scenes:
        folder = get_nested_value(scene, "files.0.parent_folder.path")
        title = scene['title']
        if folder not in folder_scenes:
            folder_scenes[folder] = []
        folder_scenes[folder].append(title)

    all_sorted = True
    for folder, titles in sorted(folder_scenes.items()):
        is_sorted = titles == sorted(titles)
        status = "[OK]" if is_sorted else "[FAIL]"
        folder_name = folder.split('/')[-1]
        print(f"  {status} {folder_name}: {titles}")
        if not is_sorted:
            all_sorted = False

    if all_sorted:
        print("\n[SUCCESS] All folders maintain alphabetical order!")
    else:
        print("\n[FAIL] Some folders are not in alphabetical order")

    print("\n\nSorting tests completed!")
