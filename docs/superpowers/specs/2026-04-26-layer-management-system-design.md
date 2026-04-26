# Layer Management System Design

## Overview

A Python library built on Pillow for managing image layers and compositing them into a final output. The system provides CRUD operations for layers and renders them in order using appropriate Pillow compositing methods based on image color modes.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        LayerManager                         │
│  - layers: dict[str, Layer]                                │
│  - canvas_size: tuple[int, int]                            │
│  - add_layer(), remove_layer(), get_layer(), list_layers() │
│  - render() -> Image                                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                           Layer                             │
│  - image: Image                                            │
│  - name: str                                               │
│  - uuid: str  # SHA256 hash of image data                 │
│  - position: tuple[int, int]  # (x, y) top-left corner     │
│  - mode: str  # "RGB" or "RGBA"                            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         Compositor                          │
│  - _compute_overlap()  # calculate overlapping region      │
│  - _crop_to_overlap()   # crop layer to overlapping area   │
│  - _pad_to_target()     # pad cropped layer to target size │
│  - _composite()         # execute paste or alpha_composite │
└─────────────────────────────────────────────────────────────┘
```

## Data Model

### Layer

| Field     | Type          | Description                              |
|-----------|---------------|------------------------------------------|
| image     | `PIL.Image`   | The image data                           |
| name      | `str`         | Unique identifier for the layer          |
| uuid      | `str`         | SHA256 hash of image data (image.tobytes()) |
| position  | `tuple[int, int]` | Top-left corner position (x, y)      |
| mode      | `str`         | Image mode: "RGB" or "RGBA"              |

### LayerManager

| Field        | Type                    | Description                        |
|--------------|-------------------------|------------------------------------|
| layers       | `dict[str, Layer]`      | Layer storage, keyed by name        |
| layer_order  | `list[str]`             | Ordered list of layer names (for insertion) |
| canvas_size  | `tuple[int, int]`      | Output canvas size (width, height) |

## Core Operations

### LayerManager.add_layer(image, name, position=(0, 0))

Add a new layer to the manager (appends to end of layer order).

- `image`: PIL Image object (RGB or RGBA)
- `name`: Unique layer name (raises `ValueError` if duplicate)
- `position`: Top-left corner position, defaults to (0, 0)
- Returns: `Layer` instance
- Side effect: If this is the first layer, sets `canvas_size` to image size
- UUID: Computed as SHA256 hash of `image.tobytes()`

### LayerManager.insert_layer(image, name, position=(0, 0), index=None)

Insert a layer at a specific position in the layer order.

- `image`: PIL Image object (RGB or RGBA)
- `name`: Unique layer name (raises `ValueError` if duplicate)
- `position`: Top-left corner position, defaults to (0, 0)
- `index`: Target position in layer order (0 = bottom, last = top)
  - If `None`: behaves like `add_layer` (appends to top)
  - If 0: inserts at bottom (renders first)
  - If >= len(layers): appends to top
- Returns: `Layer` instance
- UUID: Same computation as `add_layer`

### LayerManager.remove_layer(name)

Remove a layer by name.

- `name`: Layer name
- Raises: `KeyError` if layer not found

### LayerManager.get_layer(name) -> Layer

Retrieve a layer by name.

### LayerManager.list_layers() -> list[Layer]

Return all layers in render order (order of addition).

### LayerManager.render() -> Image

Composite all layers into a single image.

- Creates a new blank canvas with `canvas_size`
- Iterates through layers in order, compositing each onto the canvas
- Returns: Final composited `PIL.Image`

## Rendering Logic

### Mode Combination Rules

| Background Mode | Layer Mode | Method                           |
|-----------------|------------|----------------------------------|
| RGB             | RGB        | `paste(background, layer, pos)`  |
| RGB             | RGBA       | `paste(background, layer, pos, layer)` — layer 自身作为 mask |
| RGBA            | RGB        | Convert RGB to RGBA (a=255), then `alpha_composite` |
| RGBA            | RGBA       | `alpha_composite` (with overlap handling) |

### Overlap Computation

For each layer compositing operation:

1. Compute overlapping region:
   ```
   overlap = (
       max(bg_x, layer_x),           # left
       max(bg_y, layer_y),           # top
       min(bg_x + bg_w, layer_x + layer_w),  # right
       min(bg_y + bg_h, layer_y + layer_h)   # bottom
   )
   ```

2. If `overlap[2] <= overlap[0]` or `overlap[3] <= overlap[1]`, no overlap → skip

3. For `alpha_composite` (RGBA + RGBA):
   - Crop layer image to overlap region
   - Pad cropped layer to match background size (paste onto transparent canvas)
   - Execute `Image.alpha_composite(background, padded_layer)`
   - The original layer image is never modified

### RGBA from RGB Conversion

When compositing RGBA over RGBA but layer is RGB:
- Create a new RGBA image with same size
- Copy RGB data into new image
- Set all alpha channel to 255 (fully opaque)
- Use this converted copy for compositing (original unchanged)

## Error Handling

| Scenario                    | Behavior                                    |
|-----------------------------|---------------------------------------------|
| Duplicate layer name        | Raises `ValueError`                         |
| Layer not found             | Raises `KeyError`                           |
| Empty manager (no layers)   | `render()` raises `RuntimeError`            |
| First layer sets canvas     | Subsequent layers clipped to canvas bounds  |
| Index out of range          | Clamps to valid range (0 to len)            |

## File Structure

```
layer_system/
├── __init__.py          # Exports LayerManager, Layer
├── layer.py             # Layer class
├── manager.py           # LayerManager class
└── compositor.py        # Compositing logic
```

## Usage Example

```python
from PIL import Image
from layer_system import LayerManager

# Create manager
manager = LayerManager()

# Add layers
bg = Image.open("background.png")
layer1 = manager.add_layer(bg, "background", position=(0, 0))

logo = Image.open("logo.png")
layer2 = manager.add_layer(logo, "logo", position=(100, 100))

# Insert layer at specific position (insert at bottom, renders first)
watermark = Image.open("watermark.png")
wm_layer = manager.insert_layer(watermark, "watermark", position=(50, 50), index=0)

# Insert layer at top (same as add_layer)
overlay = Image.open("overlay.png")
ov_layer = manager.insert_layer(overlay, "overlay", position=(0, 0), index=None)

# Render
result = manager.render()
result.save("output.png")

# Query
all_layers = manager.list_layers()  # [background, watermark, logo, overlay]
top_layer = manager.get_layer("logo")
manager.remove_layer("logo")
```

## Dependencies

- Python 3.8+
- Pillow 10.0+

## Out of Scope

- Blend modes (multiply, screen, overlay, etc.)
- Layer opacity parameter (use image alpha channel)
- Layer grouping
- Non-image layer types (text, shapes)
- Image loading from files (user provides PIL Image)
- Transform operations (scale, rotate, flip)

## Testing Plan

### Approach

使用 `test_images/` 中的图片模拟各种操作，每步操作后 render 一次保存到单独文件夹，供人工评审。

### 测试用例（概要）

| 测试项 | 操作序列 | 验证点 |
|--------|----------|--------|
| 基本增删 | add → remove | 图层正确添加/移除 |
| 插入底层 | add → insert(index=0) | 新图层渲染在底层 |
| 插入中层 | add → add → insert(index=1) | 插入位置正确 |
| RGB叠加 | RGB底 + RGB层 | paste正常 |
| RGBA叠加 | RGBA底 + RGBA层 | alpha_composite + overlap裁剪 |
| 混合模式 | RGBA底 + RGB层 | RGB转RGBA后composite |
| 重叠计算 | 部分重叠/无重叠 | 裁剪区域正确 |

### 输出结构

每个测试用例一个文件夹，每步操作保存一张中间结果图：`step1_{操作}.png`

详细测试用例设计见：`docs/superpowers/specs/2026-04-26-layer-management-system-test-plan.md`
