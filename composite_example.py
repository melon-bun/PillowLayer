from PIL import Image
from PillowLayer import LayerManager

manager = LayerManager()

# 添加图层 (position 坐标预留)
gradient = Image.open("test_images/gradient_blue.png")
manager.add_layer(gradient, "gradient", position=(0, 0))

image3 = Image.open("test_images/image3.png")
manager.add_layer(image3, "image3", position=(10, 10))

image2 = Image.open("test_images/image2_rgba.png")
manager.add_layer(image2, "image2", position=(50, 300))

image1 = Image.open("test_images/image1_rgb.png")
manager.add_layer(image1, "image1", position=(100, 100))

print(manager.list_layers())
print(manager.remove_layer("image1"))

# 渲染最终图像
result = manager.render()
result.save("output.png")
