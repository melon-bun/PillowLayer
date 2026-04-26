# layer-system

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
git clone https://github.com/your-username/layer-system.git
cd layer-system

# pip 安装
pip install .

# 或开发模式安装（含测试依赖）
pip install -e ".[dev]"
```

## 快速开始

```python
from PIL import Image
from layer_system import LayerManager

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

## API

### Layer

表示单个图层，由 `LayerManager` 自动创建。

| 属性 | 类型 | 说明 |
|------|------|------|
| `name` | `str` | 图层名称（同一 manager 内唯一） |
| `image` | `PIL.Image` | 图层图像数据 |
| `uuid` | `str` | 图像数据的 SHA256 哈希值 |
| `position` | `tuple[int, int]` | 左上角坐标 (x, y) |
| `mode` | `str` | 图像模式：`"RGB"` 或 `"RGBA"` |

### LayerManager

管理图层堆栈并合成最终图像。

```python
manager = LayerManager()
```

#### add_layer(image, name, position=(0, 0)) -> Layer

在图层栈顶部添加图层。第一个图层决定输出画布的尺寸。

```python
manager.add_layer(img, "bg", position=(0, 0))
```

#### insert_layer(image, name, position=(0, 0), index=None) -> Layer

在指定位置插入图层。`index=0` 插入到底层，`index=None` 等同于 `add_layer`。

```python
manager.insert_layer(img, "bottom", position=(0, 0), index=0)
```

#### remove_layer(name) -> None

按名称删除图层。图层不存在时抛出 `KeyError`。

```python
manager.remove_layer("logo")
```

#### get_layer(name) -> Layer

按名称获取图层。图层不存在时抛出 `KeyError`。

```python
layer = manager.get_layer("bg")
```

#### list_layers() -> list[Layer]

返回所有图层，按渲染顺序排列（底层 → 顶层）。

```python
for layer in manager.list_layers():
    print(layer.name)
```

#### render() -> PIL.Image

合成所有图层并返回最终图像。manager 为空时抛出 `RuntimeError`。

```python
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

## 许可证

MIT
