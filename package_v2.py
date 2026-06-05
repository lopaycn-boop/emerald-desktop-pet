import os
import shutil
import zipfile
import stat
work_dir = r"C:\Users\ADMIN\aipywork\2"
dist_new = os.path.join(work_dir, "dist_new", "翡翠桌宠")
# 不删旧dist，直接把新打包结果放到dist_v2
dist_v2 = os.path.join(work_dir, "dist", "翡翠桌宠APP_v2")
if os.path.exists(dist_v2):
    # 强制删除，处理权限问题
    def remove_readonly(func, path, excinfo):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(dist_v2, onerror=remove_readonly)
    print("清理旧dist_v2目录")
shutil.copytree(dist_new, os.path.join(dist_v2, "翡翠桌宠"))
print(f"✅ 已复制到 {dist_v2}")
# 创建ZIP压缩包
zip_path = os.path.join(work_dir, "dist", "翡翠桌宠APP_v2.zip")
if os.path.exists(zip_path):
    os.remove(zip_path)
print("正在创建ZIP压缩包...")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    source_dir = os.path.join(dist_v2, "翡翠桌宠")
    for root, dirs, files in os.walk(source_dir):
        for f in files:
            full_path = os.path.join(root, f)
            arcname = os.path.relpath(full_path, dist_v2)
            try:
                zf.write(full_path, arcname)
            except PermissionError:
                os.chmod(full_path, stat.S_IWRITE)
                zf.write(full_path, arcname)
zip_size = os.path.getsize(zip_path)
print(f"✅ ZIP压缩包创建成功")
print(f"ZIP大小: {zip_size / 1024 / 1024:.2f} MB")
# 验证Logo
logo_path = os.path.join(dist_v2, "翡翠桌宠", "_internal", "photo_2026-03-13_06-42-10.jpg")
if os.path.exists(logo_path):
    print(f"✅ Logo图片确认存在！大小: {os.path.getsize(logo_path)} 字节")
else:
    print("⚠️ Logo不在_internal中，搜索...")
    for root, dirs, files in os.walk(dist_v2):
        for f in files:
            if 'photo' in f:
                print(f"  找到: {os.path.join(root, f)}")
# 交付物摘要
exe_path = os.path.join(dist_v2, "翡翠桌宠", "翡翠桌宠.exe")
print(f"\n=== 交付物摘要 ===")
print(f"主程序: 翡翠桌宠.exe ({os.path.getsize(exe_path) / 1024 / 1024:.2f} MB)")
print(f"Logo图片: photo_2026-03-13_06-42-10.jpg ({os.path.getsize(logo_path) / 1024:.1f} KB)")
print(f"ZIP压缩包: 翡翠桌宠APP_v2.zip ({zip_size / 1024 / 1024:.2f} MB)")
# 更新交付说明
delivery_md = os.path.join(work_dir, "dist", "交付说明_v2.md")
content = """# 🐾 翡翠桌宠APP · 交付说明（Logo更新版）
## 📦 交付物
- **压缩包**: `翡翠桌宠APP_v2.zip`
- **解压后**: `翡翠桌宠/` 文件夹
- **主程序**: `翡翠桌宠.exe`
## 🚀 使用方法
1. 将 `翡翠桌宠APP_v2.zip` 解压到任意位置
2. 打开解压后的 `翡翠桌宠` 文件夹
3. 双击 `翡翠桌宠.exe` 即可运行
## ⚙️ 功能说明
- **点击桌宠**: 互动对话（随机气泡）
- **拖拽桌宠**: 移动位置
- **双击桌宠**: 打开设置面板
- **右键菜单**: 换装/隐藏/退出等
- **滚轮缩放**: 调整桌宠大小
## 🎨 Logo说明
- 桌宠头像使用您提供的 `photo_2026-03-13_06-42-10.jpg` 作为Logo
- 图片已处理为圆形头像，带光效边框
- Logo已嵌入APP打包中，无需额外放置
## ⚠️ 注意事项
- 首次运行可能被Windows Defender拦截，点击"更多信息"→"仍要运行"
- 桌宠默认置顶显示，可在设置中关闭
- 配置文件会在首次运行后自动生成
## 🛠️ 技术信息
- **打包工具**: PyInstaller 6.x
- **Python版本**: 3.12
- **GUI框架**: Tkinter + Pillow
- **操作系统**: Windows 10/11
"""
with open(delivery_md, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"✅ 交付说明已更新")
# 清理临时文件
for d in ['build', 'dist_new']:
    path = os.path.join(work_dir, d)
    if os.path.exists(path):
        def remove_readonly(func, path, excinfo):
            os.chmod(path, stat.S_IWRITE)
            func(path)
        shutil.rmtree(path, onerror=remove_readonly)
        print(f"清理临时目录: {path}")
spec_file = os.path.join(work_dir, "翡翠桌宠.spec")
if os.path.exists(spec_file):
    os.remove(spec_file)
    print(f"清理spec文件")
print("\n🎉 全部完成！翡翠桌宠APP已用新Logo重新打包！")