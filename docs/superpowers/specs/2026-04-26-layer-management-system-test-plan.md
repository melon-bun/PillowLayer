# Layer Management System Test Plan

## Test Environment

### Test Images

Located in `test_images/`:

| File | Mode | Size | Description |
|------|------|------|-------------|
| `image1_rgb.png` | RGB | ~100x100 | Simple RGB test image |
| `image2_rgba.png` | RGBA | ~100x100 | Simple RGBA test image |
| `image3.png` | ? | 480x270 | Larger test image |

## Test Cases

### 1. test_add

**目的**: 验证基本 add_layer 功能

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "logo", position=(50, 50))`

**输出**:
```
tests/test_add/
├── step1_add_bg.png      # 仅背景图层
└── step2_add_logo.png    # 背景 + logo
```

**验证点**:
- 第一个图层设置画布尺寸
- 第二个图层正确叠加在第一个之上

---

### 2. test_add_remove

**目的**: 验证 remove_layer 功能

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "logo", position=(50, 50))`
3. `remove_layer("logo")`

**输出**:
```
tests/test_add_remove/
├── step1_add_bg.png
├── step2_add_logo.png
└── step3_remove_logo.png
```

**验证点**:
- logo 被移除后，render 结果中不再包含 logo

---

### 3. test_insert_bottom

**目的**: 验证 insert_layer(index=0) 插入到底层

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "logo", position=(50, 50))`
3. `insert_layer(image3.png, "wm", position=(0,0), index=0)`

**输出**:
```
tests/test_insert_bottom/
├── step1_add_bg.png
├── step2_add_logo.png
└── step3_insert_wm_bottom.png
```

**验证点**:
- wm 应该渲染在最底层（最先被渲染）
- 最终顺序: wm → bg → logo

---

### 4. test_insert_middle

**目的**: 验证 insert_layer 插入到中间

**操作序列**:
1. `add_layer(image1_rgb, "layer0", position=(0,0))`
2. `add_layer(image2_rgba, "layer1", position=(20,20))`
3. `insert_layer(image3.png, "layer2", position=(10,10), index=1)`

**输出**:
```
tests/test_insert_middle/
├── step1_add_layer0.png
├── step2_add_layer1.png
└── step3_insert_layer2_middle.png
```

**验证点**:
- 最终顺序: layer0 → layer2 → layer1

---

### 5. test_insert_top

**目的**: 验证 insert_layer(index=None) 插入到顶层

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `insert_layer(image2_rgba, "top", position=(30,30), index=None)`

**输出**:
```
tests/test_insert_top/
├── step1_add_bg.png
└── step2_insert_top.png
```

**验证点**:
- top 渲染在最上层

---

### 6. test_render_rgb_rgb

**目的**: 验证 RGB over RGB 使用 paste

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image1_rgb.copy(), "top", position=(20,20))`

**输出**:
```
tests/test_render_rgb_rgb/
├── step1_add_bg.png
└── step2_add_top.png
```

---

### 7. test_render_rgb_rgba

**目的**: 验证 RGB 底 + RGBA 层使用 paste

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "logo", position=(20,20))`

**输出**:
```
tests/test_render_rgb_rgba/
├── step1_add_bg.png
└── step2_add_rgba.png
```

---

### 8. test_render_rgba_rgb

**目的**: 验证 RGBA 底 + RGB 层使用 alpha_composite

**操作序列**:
1. `add_layer(image2_rgba, "bg", position=(0,0))`
2. `add_layer(image1_rgb, "top", position=(20,20))`

**输出**:
```
tests/test_render_rgba_rgb/
├── step1_add_rgba_bg.png
└── step2_add_rgb_top.png
```

**验证点**:
- RGB 转换为 RGBA（全透明 alpha）后正确叠加

---

### 9. test_render_rgba_rgba

**目的**: 验证 RGBA over RGBA 使用 alpha_composite + overlap

**操作序列**:
1. `add_layer(image2_rgba, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "top", position=(30,30))`

**输出**:
```
tests/test_render_rgba_rgba/
├── step1_add_rgba_bg.png
└── step2_add_rgba_top.png
```

**验证点**:
- 只有重叠区域使用 alpha_composite
- 超出部分被裁剪

---

### 10. test_overlap_partial

**目的**: 验证部分重叠时的裁剪处理

**操作序列**:
1. `add_layer(image3.png, "bg", position=(0,0))`
2. `add_layer(image1_rgb, "logo", position=(400, 200))`  # 部分超出

**输出**:
```
tests/test_overlap_partial/
├── step1_add_bg.png
└── step2_add_partial_overlap.png
```

**验证点**:
- 超出的部分被裁剪，只渲染在画布内的部分

---

### 11. test_overlap_none

**目的**: 验证无重叠时的处理

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image1_rgb, "logo", position=(200, 200))`  # 完全不重叠

**输出**:
```
tests/test_overlap_none/
├── step1_add_bg.png
└── step2_add_no_overlap.png
```

---

### 12. test_error_duplicate_name

**目的**: 验证重复名称抛出 ValueError

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `add_layer(image2_rgba, "bg", position=(10,10))`  # 重复名称

**输出**:
- 应抛出 `ValueError`

---

### 13. test_error_not_found

**目的**: 验证获取不存在的图层抛出 KeyError

**操作序列**:
1. `add_layer(image1_rgb, "bg", position=(0,0))`
2. `get_layer("not_exist")`

**输出**:
- 应抛出 `KeyError`

---

### 14. test_error_render_empty

**目的**: 验证空 manager 渲染抛出 RuntimeError

**操作序列**:
1. `manager = LayerManager()`
2. `manager.render()`

**输出**:
- 应抛出 `RuntimeError`

---

### 15. test_uuid

**目的**: 验证 uuid 由图片数据生成

**操作序列**:
1. `add_layer(image1_rgb, "layer1", position=(0,0))`
2. `add_layer(image1_rgb.copy(), "layer2", position=(10,10))`
3. 检查两个图层的 uuid 是否相同

**验证点**:
- 内容相同的图片 uuid 相同
- 内容不同的图片 uuid 不同

## Execution

```bash
python -m pytest tests/ -v
```

Each test will:
1. Create output directory under `tests/`
2. Execute operation sequence
3. Save render result after each operation
4. Verify final state
