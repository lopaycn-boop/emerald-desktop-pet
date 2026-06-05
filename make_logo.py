from PIL import Image, ImageDraw
import os
import math
def make_rounded_corners(img, radius):
    """给图片添加圆角"""
    mask = Image.new('L', img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, img.size[0], img.size[1]], radius, fill=255)
    result = Image.new('RGBA', img.size, (0, 0, 0, 0))
    result.paste(img, (0, 0), mask)
    return result
def create_app_logo(input_path, output_dir):
    """制作APP Logo多种尺寸"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 打开图片
    img = Image.open(input_path)
    
    # 转换为RGBA
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    # 裁剪为正方形（居中裁剪）
    width, height = img.size
    if width != height:
        min_side = min(width, height)
        left = (width - min_side) // 2
        top = (height - min_side) // 2
        right = left + min_side
        bottom = top + min_side
        img = img.crop((left, top, right, bottom))
    
    # 添加圆角
    radius = min(img.size) // 5
    img = make_rounded_corners(img, radius)
    
    # 生成APP常用尺寸
    sizes = {
        '1024x1024': (1024, 1024),  # App Store
        '512x512': (512, 512),      # 通用
        '256x256': (256, 256),      # 桌面图标
        '128x128': (128, 128),      # 小图标
        '64x64': (64, 64),          # 更小
        '32x32': (32, 32),          # 任务栏
        '16x16': (16, 16),          # 最小
    }
    
    results = []
    for name, size in sizes.items():
        resized = img.resize(size, Image.LANCZOS)
        output_path = os.path.join(output_dir, f'app_logo_{name}.png')
        resized.save(output_path, 'PNG')
        results.append(output_path)
        print(f'✅ 已生成: {name} -> {output_path}')
    
    # 生成ICO文件（Windows图标）
    ico_path = os.path.join(output_dir, 'app_logo.ico')
    img_ico = img.resize((256, 256), Image.LANCZOS)
    img_ico.save(ico_path, format='ICO', sizes=[(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)])
    results.append(ico_path)
    print(f'✅ 已生成: ICO -> {ico_path}')
    
    return results
if __name__ == '__main__':
    input_path = r'C:\Users\ADMIN\Desktop\photo_2026-03-13_06-42-10.jpg'
    output_dir = r'C:\Users\ADMIN\aipywork\2\app_logo'
    
    print('🎨 开始制作APP Logo...')
    results = create_app_logo(input_path, output_dir)
    print(f'\n🎉 完成！共生成 {len(results)} 个文件')
    utils.set_state(success=True, result=f'APP Logo已生成到: {output_dir}')