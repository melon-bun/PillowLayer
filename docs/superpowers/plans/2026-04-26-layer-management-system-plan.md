# Layer Management System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python library on Pillow for managing image layers with CRUD operations and compositing rendering.

**Architecture:** Three-layer design - `Layer` (data), `LayerManager` (CRUD), `Compositor` (rendering logic). LayerManager delegates rendering to Compositor which handles mode-based compositing strategies.

**Tech Stack:** Python 3.8+, Pillow 10.0+

---

## File Structure

```
layer_system/
├── __init__.py          # Exports LayerManager, Layer
├── layer.py             # Layer class with uuid generation
├── manager.py           # LayerManager class with CRUD + render
└── compositor.py        # Compositing logic (overlap, paste, alpha_composite)
```

---

## Task 1: Layer Class

**Files:**
- Create: `layer_system/layer.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_layer.py
import hashlib
from PIL import Image
import pytest

def test_layer_creation():
    from layer_system import Layer
    img = Image.new('RGB', (100, 100), color='red')
    layer = Layer(img, "test", (10, 20))
    assert layer.name == "test"
    assert layer.position == (10, 20)
    assert layer.mode == "RGB"
    assert layer.image.size == (100, 100)

def test_layer_uuid_from_image():
    from layer_system import Layer
    img = Image.new('RGB', (100, 100), color='red')
    layer = Layer(img, "test", (0, 0))
    # UUID is SHA256 of image.tobytes()
    expected_uuid = hashlib.sha256(img.tobytes()).hexdigest()
    assert layer.uuid == expected_uuid

def test_layer_uuid_same_for_same_image():
    from layer_system import Layer
    img1 = Image.new('RGB', (100, 100), color='red')
    img2 = Image.new('RGB', (100, 100), color='red')
    layer1 = Layer(img1, "test1", (0, 0))
    layer2 = Layer(img2, "test2", (0, 0))
    assert layer1.uuid == layer2.uuid

def test_layer_uuid_different_for_different_image():
    from layer_system import Layer
    img1 = Image.new('RGB', (100, 100), color='red')
    img2 = Image.new('RGB', (100, 100), color='blue')
    layer1 = Layer(img1, "test1", (0, 0))
    layer2 = Layer(img2, "test2", (0, 0))
    assert layer1.uuid != layer2.uuid
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_layer.py -v`
Expected: FAIL - ModuleNotFoundError: No module named 'layer_system'

- [ ] **Step 3: Write minimal implementation**

```python
# layer_system/layer.py
import hashlib
from PIL import Image


class Layer:
    def __init__(self, image: Image.Image, name: str, position: tuple[int, int]):
        if image.mode not in ("RGB", "RGBA"):
            raise ValueError(f"Unsupported image mode: {image.mode}. Must be RGB or RGBA.")
        self._image = image
        self._name = name
        self._position = position
        self._uuid = hashlib.sha256(image.tobytes()).hexdigest()

    @property
    def image(self) -> Image.Image:
        return self._image

    @property
    def name(self) -> str:
        return self._name

    @property
    def uuid(self) -> str:
        return self._uuid

    @property
    def position(self) -> tuple[int, int]:
        return self._position

    @property
    def mode(self) -> str:
        return self._image.mode
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_layer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add layer_system/layer.py tests/test_layer.py
git commit -m "feat: add Layer class with uuid generation"
```

---

## Task 2: Compositor Class

**Files:**
- Create: `layer_system/compositor.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_compositor.py
from PIL import Image
import pytest

def test_compute_overlap_no_overlap():
    from layer_system.compositor import Compositor
    comp = Compositor()
    # Two images that don't overlap
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(200, 200), layer_size=(50, 50)
    )
    assert overlap is None  # No overlap

def test_compute_overlap_partial():
    from layer_system.compositor import Compositor
    comp = Compositor()
    # Layer at (80, 80) size 50x50, bg at (0, 0) size 100x100
    # Overlap should be (80, 80, 100, 100)
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(80, 80), layer_size=(50, 50)
    )
    assert overlap == (80, 80, 100, 100)

def test_compute_overlap_complete():
    from layer_system.compositor import Compositor
    comp = Compositor()
    # Layer completely inside bg
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(20, 20), layer_size=(50, 50)
    )
    assert overlap == (20, 20, 70, 70)

def test_rgba_over_rgba_alpha_composite():
    from layer_system.compositor import Compositor
    comp = Compositor()
    # Create RGBA background and RGBA layer with offset
    bg = Image.new('RGBA', (100, 100), (255, 0, 0, 255))  # Red
    layer_img = Image.new('RGBA', (50, 50), (0, 0, 255, 128))  # Blue semi-transparent
    # bg at (0,0), layer at (25, 25) - overlap region (25,25,75,75)
    result = comp._render_layer(bg, layer_img, (25, 25))
    assert result.mode == "RGBA"
    assert result.size == (100, 100)

def test_rgb_over_rgb_paste():
    from layer_system.compositor import Compositor
    comp = Compositor()
    bg = Image.new('RGB', (100, 100), (255, 0, 0))  # Red
    layer_img = Image.new('RGB', (50, 50), (0, 0, 255))  # Blue
    result = comp._render_layer(bg, layer_img, (25, 25))
    assert result.mode == "RGB"
    assert result.size == (100, 100)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_compositor.py -v`
Expected: FAIL - ModuleNotFoundError

- [ ] **Step 3: Write minimal implementation**

```python
# layer_system/compositor.py
from PIL import Image
from typing import Optional, Tuple


class Compositor:
    """Handles compositing logic for layer rendering."""

    def _compute_overlap(
        self,
        bg_pos: Tuple[int, int],
        bg_size: Tuple[int, int],
        layer_pos: Tuple[int, int],
        layer_size: Tuple[int, int]
    ) -> Optional[Tuple[int, int, int, int]]:
        """Compute overlapping region between background and layer."""
        left = max(bg_pos[0], layer_pos[0])
        top = max(bg_pos[1], layer_pos[1])
        right = min(bg_pos[0] + bg_size[0], layer_pos[0] + layer_size[0])
        bottom = min(bg_pos[1] + bg_size[1], layer_pos[1] + layer_size[1])

        if right <= left or bottom <= top:
            return None  # No overlap

        return (left, top, right, bottom)

    def _crop_to_overlap(
        self,
        image: Image.Image,
        overlap: Tuple[int, int, int, int],
        layer_pos: Tuple[int, int]
    ) -> Image.Image:
        """Crop image to the overlapping region (in image coordinates)."""
        left, top, right, bottom = overlap
        # Convert to image-local coordinates
        img_left = left - layer_pos[0]
        img_top = top - layer_pos[1]
        img_right = right - layer_pos[0]
        img_bottom = bottom - layer_pos[1]
        return image.crop((img_left, img_top, img_right, img_bottom))

    def _pad_to_target(self, cropped: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """Pad cropped image to target size with transparent background."""
        padded = Image.new('RGBA', target_size, (0, 0, 0, 0))
        padded.paste(cropped, (0, 0))
        return padded

    def _render_layer(
        self,
        background: Image.Image,
        layer_image: Image.Image,
        layer_position: Tuple[int, int]
    ) -> Image.Image:
        """Render a single layer onto the background."""
        bg_mode = background.mode
        layer_mode = layer_image.mode

        # Case 1: RGB background - use paste for both RGB and RGBA layers
        if bg_mode == "RGB":
            result = background.copy()
            result.paste(layer_image, layer_position)
            return result

        # Case 2: RGBA background
        if bg_mode == "RGBA":
            # Case 2a: RGBA layer - use alpha_composite with overlap handling
            if layer_mode == "RGBA":
                overlap = self._compute_overlap(
                    bg_pos=(0, 0), bg_size=background.size,
                    layer_pos=layer_position, layer_size=layer_image.size
                )
                if overlap is None:
                    return background.copy()

                # Crop layer to overlap region
                cropped = self._crop_to_overlap(layer_image, overlap, layer_position)
                # Pad to background size
                padded = self._pad_to_target(cropped, background.size)
                # Composite
                return Image.alpha_composite(background, padded)

            # Case 2b: RGB layer - convert to RGBA then use alpha_composite
            if layer_mode == "RGB":
                # Convert RGB to RGBA with full opacity
                rgba_layer = Image.new('RGBA', layer_image.size, (0, 0, 0, 255))
                rgba_layer.paste(layer_image, (0, 0))
                # Now treat as RGBA case
                overlap = self._compute_overlap(
                    bg_pos=(0, 0), bg_size=background.size,
                    layer_pos=layer_position, layer_size=layer_image.size
                )
                if overlap is None:
                    return background.copy()

                cropped = self._crop_to_overlap(rgba_layer, overlap, layer_position)
                padded = self._pad_to_target(cropped, background.size)
                return Image.alpha_composite(background, padded)

        # Fallback (should not reach here given mode validation)
        raise ValueError(f"Unsupported mode combination: {bg_mode} over {layer_mode}")

    def composite(self, canvas: Image.Image, layer_image: Image.Image, layer_position: Tuple[int, int]) -> Image.Image:
        """Public method to composite a layer onto the canvas."""
        return self._render_layer(canvas, layer_image, layer_position)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_compositor.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add layer_system/compositor.py tests/test_compositor.py
git commit -m "feat: add Compositor class with overlap handling and alpha_composite"
```

---

## Task 3: LayerManager Class

**Files:**
- Create: `layer_system/manager.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_manager.py
from PIL import Image
import pytest
import os
import shutil

def test_add_layer():
    from layer_system import LayerManager
    manager = LayerManager()
    img = Image.new('RGB', (100, 100), color='red')
    layer = manager.add_layer(img, "bg", position=(0, 0))
    assert layer.name == "bg"
    assert manager.canvas_size == (100, 100)

def test_add_layer_sets_canvas_size():
    from layer_system import LayerManager
    manager = LayerManager()
    img1 = Image.new('RGB', (100, 100), color='red')
    manager.add_layer(img1, "layer1", position=(0, 0))
    assert manager.canvas_size == (100, 100)

def test_add_layer_duplicate_name():
    from layer_system import LayerManager
    manager = LayerManager()
    img1 = Image.new('RGB', (100, 100), color='red')
    img2 = Image.new('RGB', (50, 50), color='blue')
    manager.add_layer(img1, "bg", position=(0, 0))
    with pytest.raises(ValueError):
        manager.add_layer(img2, "bg", position=(0, 0))

def test_insert_layer_bottom():
    from layer_system import LayerManager
    manager = LayerManager()
    img1 = Image.new('RGB', (100, 100), color='red')
    img2 = Image.new('RGB', (50, 50), color='blue')
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.add_layer(img2, "top", position=(0, 0))
    # Insert at bottom
    img3 = Image.new('RGB', (30, 30), color='green')
    manager.insert_layer(img3, "bottom", position=(0, 0), index=0)
    layers = manager.list_layers()
    assert layers[0].name == "bottom"
    assert layers[1].name == "bg"
    assert layers[2].name == "top"

def test_insert_layer_none_append():
    from layer_system import LayerManager
    manager = LayerManager()
    img1 = Image.new('RGB', (100, 100), color='red')
    manager.add_layer(img1, "bg", position=(0, 0))
    img2 = Image.new('RGB', (50, 50), color='blue')
    manager.insert_layer(img2, "top", position=(0, 0), index=None)
    layers = manager.list_layers()
    assert layers[0].name == "bg"
    assert layers[1].name == "top"

def test_remove_layer():
    from layer_system import LayerManager
    manager = LayerManager()
    img1 = Image.new('RGB', (100, 100), color='red')
    img2 = Image.new('RGB', (50, 50), color='blue')
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.add_layer(img2, "top", position=(0, 0))
    manager.remove_layer("bg")
    layers = manager.list_layers()
    assert len(layers) == 1
    assert layers[0].name == "top"

def test_remove_layer_not_found():
    from layer_system import LayerManager
    manager = LayerManager()
    img = Image.new('RGB', (100, 100), color='red')
    manager.add_layer(img, "bg", position=(0, 0))
    with pytest.raises(KeyError):
        manager.remove_layer("not_exist")

def test_get_layer():
    from layer_system import LayerManager
    manager = LayerManager()
    img = Image.new('RGB', (100, 100), color='red')
    manager.add_layer(img, "bg", position=(0, 0))
    layer = manager.get_layer("bg")
    assert layer.name == "bg"

def test_get_layer_not_found():
    from layer_system import LayerManager
    manager = LayerManager()
    with pytest.raises(KeyError):
        manager.get_layer("not_exist")

def test_render_empty_raises():
    from layer_system import LayerManager
    manager = LayerManager()
    with pytest.raises(RuntimeError):
        manager.render()

def test_render_rgb_rgb():
    from layer_system import LayerManager
    manager = LayerManager()
    bg = Image.new('RGB', (100, 100), (255, 0, 0))  # Red
    top = Image.new('RGB', (50, 50), (0, 0, 255))  # Blue
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.add_layer(top, "top", position=(25, 25))
    result = manager.render()
    assert result.mode == "RGB"
    assert result.size == (100, 100)

def test_render_rgba_rgba():
    from layer_system import LayerManager
    manager = LayerManager()
    bg = Image.new('RGBA', (100, 100), (255, 0, 0, 255))  # Red
    top = Image.new('RGBA', (50, 50), (0, 0, 255, 128))  # Blue semi-transparent
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.add_layer(top, "top", position=(25, 25))
    result = manager.render()
    assert result.mode == "RGBA"
    assert result.size == (100, 100)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_manager.py -v`
Expected: FAIL - ModuleNotFoundError

- [ ] **Step 3: Write minimal implementation**

```python
# layer_system/manager.py
from PIL import Image
from typing import Optional
from .layer import Layer
from .compositor import Compositor


class LayerManager:
    def __init__(self):
        self._layers: dict[str, Layer] = {}
        self._layer_order: list[str] = []
        self._canvas_size: Optional[tuple[int, int]] = None
        self._compositor = Compositor()

    @property
    def canvas_size(self) -> Optional[tuple[int, int]]:
        return self._canvas_size

    def add_layer(self, image: Image.Image, name: str, position: tuple[int, int] = (0, 0)) -> Layer:
        if name in self._layers:
            raise ValueError(f"Layer with name '{name}' already exists.")
        layer = Layer(image, name, position)
        self._layers[name] = layer
        self._layer_order.append(name)
        if self._canvas_size is None:
            self._canvas_size = image.size
        return layer

    def insert_layer(self, image: Image.Image, name: str, position: tuple[int, int] = (0, 0), index: Optional[int] = None) -> Layer:
        if name in self._layers:
            raise ValueError(f"Layer with name '{name}' already exists.")
        layer = Layer(image, name, position)
        self._layers[name] = layer
        if index is None or index >= len(self._layer_order):
            self._layer_order.append(name)
        else:
            # Clamp negative index to 0
            actual_index = max(0, index)
            self._layer_order.insert(actual_index, name)
        if self._canvas_size is None:
            self._canvas_size = image.size
        return layer

    def remove_layer(self, name: str) -> None:
        if name not in self._layers:
            raise KeyError(f"Layer '{name}' not found.")
        del self._layers[name]
        self._layer_order.remove(name)

    def get_layer(self, name: str) -> Layer:
        if name not in self._layers:
            raise KeyError(f"Layer '{name}' not found.")
        return self._layers[name]

    def list_layers(self) -> list[Layer]:
        return [self._layers[name] for name in self._layer_order]

    def render(self) -> Image.Image:
        if not self._layers:
            raise RuntimeError("Cannot render empty LayerManager.")
        if self._canvas_size is None:
            raise RuntimeError("Canvas size not set.")
        # Determine canvas mode from first layer
        first_layer = self._layers[self._layer_order[0]]
        canvas_mode = first_layer.mode
        canvas = Image.new(canvas_mode, self._canvas_size, (0, 0, 0, 0) if canvas_mode == "RGBA" else (0, 0, 0))
        # Render each layer in order
        for name in self._layer_order:
            layer = self._layers[name]
            canvas = self._compositor.composite(canvas, layer.image, layer.position)
        return canvas
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_manager.py -v`
Expected: PASS (or FAIL with specific issues to fix)

- [ ] **Step 5: Fix any issues and re-run tests**

If tests fail, fix the implementation inline.

- [ ] **Step 6: Commit**

```bash
git add layer_system/manager.py tests/test_manager.py
git commit -m "feat: add LayerManager class with CRUD and render"
```

---

## Task 4: Package Init

**Files:**
- Create: `layer_system/__init__.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_init.py
def test_exports():
    from layer_system import LayerManager, Layer
    assert LayerManager is not None
    assert Layer is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_init.py -v`

- [ ] **Step 3: Write implementation**

```python
# layer_system/__init__.py
from .layer import Layer
from .manager import LayerManager

__all__ = ["Layer", "LayerManager"]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_init.py -v`

- [ ] **Step 5: Commit**

```bash
git add layer_system/__init__.py
git commit -m "feat: add package init with exports"
```

---

## Task 5: Integration Tests with Image Output

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write test with image output**

```python
# tests/test_integration.py
import os
import shutil
from PIL import Image
from layer_system import LayerManager

TEST_OUTPUT_DIR = "tests_output"

def setup_function():
    if os.path.exists(TEST_OUTPUT_DIR):
        shutil.rmtree(TEST_OUTPUT_DIR)
    os.makedirs(TEST_OUTPUT_DIR)

def save_step(manager: LayerManager, name: str, step_num: int):
    result = manager.render()
    result.save(os.path.join(TEST_OUTPUT_DIR, f"step{step_num}_{name}.png"))

def test_add():
    from PIL import Image
    manager = LayerManager()
    img1 = Image.open("test_images/image1_rgb.png")
    img2 = Image.open("test_images/image2_rgba.png")
    os.makedirs(os.path.join(TEST_OUTPUT_DIR, "test_add"), exist_ok=True)
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_add", "step1_add_bg.png"))
    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_add", "step2_add_logo.png"))

def test_insert_bottom():
    manager = LayerManager()
    img1 = Image.open("test_images/image1_rgb.png")
    img2 = Image.open("test_images/image2_rgba.png")
    img3 = Image.open("test_images/image3.png")
    os.makedirs(os.path.join(TEST_OUTPUT_DIR, "test_insert_bottom"), exist_ok=True)
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_insert_bottom", "step1_add_bg.png"))
    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_insert_bottom", "step2_add_logo.png"))
    manager.insert_layer(img3, "wm", position=(0, 0), index=0)
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_insert_bottom", "step3_insert_wm_bottom.png"))

def test_remove():
    manager = LayerManager()
    img1 = Image.open("test_images/image1_rgb.png")
    img2 = Image.open("test_images/image2_rgba.png")
    os.makedirs(os.path.join(TEST_OUTPUT_DIR, "test_remove"), exist_ok=True)
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_remove", "step1_add_bg.png"))
    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_remove", "step2_add_logo.png"))
    manager.remove_layer("logo")
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_remove", "step3_remove_logo.png"))

def test_render_rgba_rgb():
    """RGBA background + RGB layer - should convert RGB to RGBA then alpha_composite"""
    manager = LayerManager()
    bg = Image.open("test_images/image2_rgba.png")  # RGBA
    layer = Image.open("test_images/image1_rgb.png")  # RGB
    os.makedirs(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgb"), exist_ok=True)
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgb", "step1_rgba_bg.png"))
    manager.add_layer(layer, "rgb_top", position=(20, 20))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgb", "step2_rgb_over_rgba.png"))

def test_render_rgba_rgba_partial_overlap():
    """RGBA background + RGBA layer with partial overlap"""
    manager = LayerManager()
    bg = Image.open("test_images/image2_rgba.png")  # RGBA
    layer = Image.open("test_images/image3.png")  # Larger image
    os.makedirs(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgba"), exist_ok=True)
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgba", "step1_rgba_bg.png"))
    # Position so only part of layer overlaps
    manager.add_layer(layer, "partial", position=(400, 200))  # Partially out of bounds
    manager.render().save(os.path.join(TEST_OUTPUT_DIR, "test_render_rgba_rgba", "step2_partial_overlap.png"))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_integration.py -v`

- [ ] **Step 3: Fix any issues and re-run**

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration tests with image output for manual review"
```

---

## Verification

Run all tests:

```bash
python -m pytest tests/ -v
```

Check image outputs in `tests_output/` folder and verify visually:
- Layer ordering is correct
- Overlap regions are handled correctly
- Mode combinations produce expected results

---

## Spec Coverage Check

| Spec Section | Implemented In |
|--------------|----------------|
| Layer data model (image, name, uuid, position, mode) | Task 1 |
| LayerManager.add_layer | Task 3 |
| LayerManager.insert_layer | Task 3 |
| LayerManager.remove_layer | Task 3 |
| LayerManager.get_layer | Task 3 |
| LayerManager.list_layers | Task 3 |
| LayerManager.render | Task 3 |
| Mode combination rules (RGB+RGB, RGB+RGBA, RGBA+RGB, RGBA+RGBA) | Task 2 |
| Overlap computation and cropping | Task 2 |
| Error handling (duplicate name, not found, empty) | Task 3 |

All spec requirements covered.