import os
# 检查源代码文件是否正确创建
source_path = r"C:\Users\ADMIN\aipywork\2\desktop_pet.py"
if os.path.exists(source_path):
    size = os.path.getsize(source_path)
    print(f"✅ 源代码文件已创建: {source_path}")
    print(f"   文件大小: {size} 字节")
    
    # 检查关键内容
    with open(source_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 验证关键函数存在
    key_functions = [
        'class DesktopPet',
        'def __init__',
        'def load_photo',
        'def setup_ui',
        'def show_speech_bubble',
        'def animate_smooth',
        'def show_settings_dialog',
        'PHOTO_PATH',
        'photo_2026-03-13_06-42-10.jpg',
    ]
    
    all_found = True
    for func in key_functions:
        if func in content:
            print(f"   ✅ 包含: {func}")
        else:
            print(f"   ❌ 缺少: {func}")
            all_found = False
    
    if all_found:
        print("\n🎉 所有关键函数和常量都已包含！源代码重建成功！")
    else:
        print("\n⚠️ 有部分内容缺失，需要补充")
else:
    print("❌ 源代码文件未创建")