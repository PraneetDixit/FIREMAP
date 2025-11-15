import ast
import copy
import json
import os
import sys
from typing import List, Tuple


def load_array_from_js(path):
    """Load the top-level array literal from a JS file and parse it to Python.

    This function finds the first '[' and the matching closing ']' (or '];')
    and uses ast.literal_eval to convert the JS array-of-arrays into a Python list.
    It assumes the file contains only the array literal (possibly with trailing commas),
    which is the case for `data.js` in this workspace.
    """
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()

    start = s.find("[")
    if start == -1:
        raise ValueError("No '[' found in the file")

    # Prefer to find the sequence '];' as the end, otherwise last ']'
    end_idx = s.rfind("];")
    if end_idx != -1:
        end = end_idx + 1
    else:
        end = s.rfind("]")
        if end == -1:
            raise ValueError("No closing ']' found in the file")

    arr_text = s[start:end]

    # Use ast.literal_eval which is safe for numeric/list literals
    try:
        data = ast.literal_eval(arr_text)
    except Exception as e:
        raise ValueError(f"Failed to parse array literal from {path}: {e}")

    return data


def ensure_16_subarrays(arr):
    """Return a new list with exactly 16 subarrays.

    Rules implemented:
    - Find the first non-empty subarray (list with len>0).
    - Replace any empty subarray ([]) with a deep copy of that first non-empty.
    - If there are fewer than 16 subarrays, append deep copies of the first non-empty
      until length is 16.
    - If there are more than 16, truncate to the first 16.
    """
    if not isinstance(arr, list):
        raise TypeError("Top-level structure is not a list")

    # Work on a deep copy to avoid mutating original
    normalized = [copy.deepcopy(item) for item in arr]

    # Find a first non-empty subarray to use as a last-resort filler
    first_non_empty = None
    for item in normalized:
        if isinstance(item, list) and len(item) > 0:
            first_non_empty = copy.deepcopy(item)
            break

    if first_non_empty is None:
        # If there's no non-empty subarray at all, default to an empty list
        first_non_empty = []

    n = len(normalized)

    # Replace empty subarrays using the immediate predecessor; if no predecessor,
    # use the nearest successor. Process left-to-right so replaced predecessors
    # can be used for later empty slots.
    for i in range(n):
        item = normalized[i]
        if isinstance(item, list) and len(item) == 0:
            replaced = False
            # look backward for predecessor
            for j in range(i - 1, -1, -1):
                if isinstance(normalized[j], list) and len(normalized[j]) > 0:
                    normalized[i] = copy.deepcopy(normalized[j])
                    replaced = True
                    break

            if not replaced:
                # look forward for successor
                for k in range(i + 1, n):
                    if isinstance(normalized[k], list) and len(normalized[k]) > 0:
                        normalized[i] = copy.deepcopy(normalized[k])
                        replaced = True
                        break

            if not replaced:
                # fallback to the first non-empty (or empty list if none found)
                normalized[i] = copy.deepcopy(first_non_empty)

    # Extend or truncate to exactly 16 items. When extending, append copies of
    # the first non-empty subarray (consistent with previous behavior).
    while len(normalized) < 16:
        normalized.append(copy.deepcopy(first_non_empty))

    if len(normalized) > 16:
        normalized = normalized[:16]

    return normalized


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data_js = os.path.join(here, "data.js")

    try:
        arr = load_array_from_js(data_js)
    except Exception as e:
        print(f"Error loading array from {data_js}: {e}", file=sys.stderr)
        sys.exit(2)

    result = ensure_16_subarrays(arr)

    # Print as JSON for readability
    print(json.dumps(result, indent=2))

    # --- Additional: draw grid and mark peripheral centers ---
    # Grid parameters per user request
    GRID_WIDTH = 6    # squares in x (width)
    GRID_HEIGHT = 4   # squares in y (height)
    SQUARE_SIZE = 10  # dimension of each square (10x10)

    def peripheral_centers_clockwise(width: int, height: int, size: int) -> List[Tuple[int, int, float, float]]:
        """Return list of (col, row, x, y) for peripheral squares in clockwise order from top-left.
        
        Numbering: 1..16 starting at top-left (0,height-1), moving right along top edge,
        then down right edge, left along bottom edge, then up left edge.
        Returns tuples: (col_index, row_index, x_center, y_center).
        """
        order = []
        # Top edge: left to right (row = height-1)
        for c in range(width):
            order.append((c, height - 1))
        # Right edge: top to bottom (col = width-1), skip top-right corner (already added)
        for r in range(height - 2, -1, -1):
            order.append((width - 1, r))
        # Bottom edge: right to left (row = 0), skip bottom-right corner
        for c in range(width - 2, -1, -1):
            order.append((c, 0))
        # Left edge: bottom to top (col = 0), skip bottom-left and top-left corners
        for r in range(1, height - 1):
            order.append((0, r))
        
        # Convert to (col, row, x, y)
        centers = []
        for (c, r) in order:
            x = (c + 0.5) * size
            y = (r + 0.5) * size
            centers.append((c, r, x, y))
        return centers

    centers = peripheral_centers_clockwise(GRID_WIDTH, GRID_HEIGHT, SQUARE_SIZE)

    # Try to plot using matplotlib; if not available, print an instruction and skip plotting.
    try:
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle

        def plot_grid(width: int, height: int, size: int, centers, save_path: str):
            fig_w = max(4, width * size / 10)
            fig_h = max(3, height * size / 10)
            fig, ax = plt.subplots(figsize=(fig_w, fig_h))

            # Draw grid squares
            for c in range(width):
                for r in range(height):
                    rect = Rectangle((c * size, r * size), size, size,
                                     fill=False, edgecolor='black', linewidth=0.8)
                    ax.add_patch(rect)

            # Plot peripheral centers as red dots with numbering 1..16
            for i, (col, row, x, y) in enumerate(centers, start=1):
                ax.scatter([x], [y], c='red', s=40, zorder=5)
                ax.text(x, y, str(i), color='white', fontsize=8, ha='center', va='center',
                        weight='bold', zorder=6)

            ax.set_xlim(0, width * size)
            ax.set_ylim(0, height * size)
            ax.set_aspect('equal')
            ax.set_xticks([])
            ax.set_yticks([])
            plt.title(f"{width}x{height} grid, peripheral centers numbered 1-16 (clockwise from top-left)")
            plt.tight_layout()
            plt.savefig(save_path)
            try:
                plt.show()
            except Exception:
                # In some headless environments show() may fail; that's fine — we saved the file.
                pass

        out_path = os.path.join(here, 'grid.png')
        plot_grid(GRID_WIDTH, GRID_HEIGHT, SQUARE_SIZE, centers, out_path)
        print(f"Saved grid plot with peripheral centers to: {out_path}")

        # --- Create heatmaps for temperature and humidity ---
        # Extract first [temp, humidity] from each of the 16 subarrays.
        # Map subarray i (0-based) to peripheral point (i+1) (1-based), which corresponds to centers[i].
        import numpy as np

        # Build full grid arrays (6x4) initialized with NaN (interior cells will remain NaN)
        temp_grid = np.full((GRID_HEIGHT, GRID_WIDTH), np.nan)
        humidity_grid = np.full((GRID_HEIGHT, GRID_WIDTH), np.nan)

        for i in range(min(len(result), len(centers))):
            subarray = result[i]
            col, row, _, _ = centers[i]
            if isinstance(subarray, list) and len(subarray) > 0:
                first_pair = subarray[0]
                if isinstance(first_pair, list) and len(first_pair) >= 2:
                    temp_val = first_pair[0]
                    humidity_val = first_pair[1]
                    temp_grid[row, col] = temp_val
                    humidity_grid[row, col] = humidity_val

        def plot_heatmap(data, title, save_path, cmap='coolwarm'):
            fig, ax = plt.subplots(figsize=(8, 5))
            # Use masked array to handle NaNs (interior cells)
            masked_data = np.ma.masked_invalid(data)
            cax = ax.imshow(masked_data, cmap=cmap, origin='lower', interpolation='nearest', aspect='auto')
            fig.colorbar(cax, ax=ax, label=title)
            ax.set_title(title)
            ax.set_xlabel('Column')
            ax.set_ylabel('Row')
            ax.set_xticks(range(GRID_WIDTH))
            ax.set_yticks(range(GRID_HEIGHT))
            plt.tight_layout()
            plt.savefig(save_path)
            try:
                plt.show()
            except Exception:
                pass

        temp_heatmap_path = os.path.join(here, 'temperature_heatmap.png')
        humidity_heatmap_path = os.path.join(here, 'humidity_heatmap.png')
        plot_heatmap(temp_grid, 'Temperature (°C)', temp_heatmap_path, cmap='coolwarm')
        plot_heatmap(humidity_grid, 'Humidity (%)', humidity_heatmap_path, cmap='Blues')
        print(f"Saved temperature heatmap to: {temp_heatmap_path}")
        print(f"Saved humidity heatmap to: {humidity_heatmap_path}")

    except ImportError:
        print("matplotlib is not installed. To see the grid, install it: pip install matplotlib", file=sys.stderr)



if __name__ == "__main__":
    main()
