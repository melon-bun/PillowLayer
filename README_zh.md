# PillowLayer

<!-- LOGO_PLACEHOLDER: Paste your logo image here (recommended: 200x80px) -->
<!-- Example: ![Logo](logo.png) -->

[English](README.md) | 中文

轻量级 Python 图层管理库，基于 [Pillow](https://python-pillow.org/) 实现对图层的增删改查和最终渲染合成。

## 功能特性

- **图层 CRUD** — 添加、删除、查询、在指定位置插入图层
- **智能合成** — 根据图像模式（RGB/RGBA）自动选择 `paste` 或 `alpha_composite`
- **重叠区域处理** — 自动计算重叠区域，处理部分超出画布边界的情况
- **内容标识** — 每个图层基于图像数据的 SHA256 哈希自动生成唯一 ID
- **纯 Pillow** — 直接操作 `PIL.Image` 对象，除 Pillow 外无其他依赖

## 安装

```bash
# 克隆仓库
git clone https://github.com/your-username/PillowLayer.git
cd PillowLayer

# pip 安装
pip install .

# 或开发模式安装（含测试依赖）
pip install -e ".[dev]"
```

## 快速开始

```python
from PIL import Image
from PillowLayer import LayerManager

manager = LayerManager()

# 添加图层
bg = Image.open("background.png")
manager.add_layer(bg, "background", position=(0, 0))

logo = Image.open("logo.png")
manager.add_layer(logo, "logo", position=(100, 100))

# 在底层插入图层
watermark = Image.open("watermark.png")
manager.insert_layer(watermark, "watermark", position=(0, 0), index=0)

# 渲染最终图像
result = manager.render()
result.save("output.png")
```

## 合成逻辑

系统根据图像模式自动选择合适的 Pillow 方法：

| 底图模式 | 叠加图模式 | 合成方法 |
|----------|-----------|---------|
| RGB | RGB | `paste(layer, pos)` |
| RGB | RGBA | `paste(layer, pos, layer)`（叠加图自身作为 mask） |
| RGBA | RGB | `alpha_composite`（自动转为 RGBA） |
| RGBA | RGBA | `alpha_composite`（裁剪重叠区域 + padding） |

图层部分或完全超出画布边界时会自动处理，仅合成重叠区域。

## API

### LayerManager

`manager = LayerManager()`

#### add_layer(image, name, position=(0, 0)) -> Layer

在图层栈顶部添加图层。第一个图层决定画布尺寸。

- `image`: PIL Image 对象（RGB 或 RGBA）
- `name`: 唯一图层名称
- `position`: 左上角坐标 (x, y)，默认 (0, 0)
- 返回: Layer 实例

#### insert_layer(image, name, position=(0, 0), index=None) -> Layer

在渲染顺序的指定位置插入图层。

- `image`: PIL Image 对象
- `name`: 唯一图层名称
- `position`: 左上角坐标 (x, y)，默认 (0, 0)
- `index`: 在图层顺序中的位置 — 0 = 底层，None = 顶层（等同于 add_layer）
- 返回: Layer 实例

#### remove_layer(name) -> None

按名称删除图层。

- 抛出: `KeyError`（图层不存在时）

#### get_layer(name) -> Layer

按名称获取图层。

- 抛出: `KeyError`（图层不存在时）

#### list_layers() -> list[Layer]

返回所有图层，按渲染顺序排列（底层 → 顶层）。

#### render() -> Image

合成所有图层并返回最终的 PIL Image。

- 抛出: `RuntimeError`（manager 为空时）

### Layer

Layer 对象由 LayerManager 方法返回，只读属性：

| 属性 | 类型 | 说明 |
|------|------|------|
| `name` | str | 图层名称 |
| `image` | PIL.Image | 图像数据 |
| `uuid` | str | 图像字节的 SHA256 哈希 |
| `position` | tuple[int, int] | 左上角坐标 (x, y) |
| `mode` | str | `"RGB"` 或 `"RGBA"` |

## 许可证

MIT
