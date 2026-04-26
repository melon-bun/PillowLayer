# PillowLayer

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
