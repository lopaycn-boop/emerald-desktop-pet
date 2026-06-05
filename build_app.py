import subprocess
import sys
import os
import shutil
# 工作目录
work_dir = r"C:\Users\ADMIN\aipywork\2"
# 确保Logo图片在工作目录中
logo_src = r"C:\Users\ADMIN\Desktop\photo_2026-03-13_06-42-10.jpg"
logo_work = r"C:\Users\ADMIN\aipywork\2\photo_2026-03-13_06-42-10.jpg"
# 如果桌面有原始图片，复制到工作目录（确保是最新版）
if os.path.exists(logo_src):
    shutil.copy2(logo_src, logo_work)
    print(f"✅ 已从桌面复制Logo到工作目录: {logo_work}")
else:
    print(f"⚠️ 桌面原始图片不存在，使用工作目录中的: {logo_work}")
# 确保工作目录中有Logo
if not os.path.exists(logo_work):
    print("❌ Logo图片不存在！")
    sys.exit(1)
print(f"Logo文件大小: {os.path.getsize(logo_work)} 字节")
# 安装PyInstaller
result = subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], capture_output=True, text=True)
print(f"PyInstaller安装: {result.stdout[:200]}")
# 清理旧的打包目录
for d in ['build', 'dist_new']:
    path = os.path.join(work_dir, d)
    if os.path.exists(path):
        shutil.rmtree(path)
        print(f"清理旧目录: {path}")
# PyInstaller打包命令
# --onedir: 目录模式（便于包含资源文件）
# --noconsole: 无命令行窗口
# --add-data: 包含Logo图片
cmd = [
    sys.executable, '-m', 'PyInstaller',
    '--onedir',
    '--noconsole',
    '--name', '翡翠桌宠',
    '--add-data', f'{logo_work};.',
    '--distpath', os.path.join(work_dir, 'dist_new'),
    '--workpath', os.path.join(work_dir, 'build'),
    '--specpath', work_dir,
    '--clean',
    '--noconfirm',
    os.path.join(work_dir, 'desktop_pet.py')
]
print(f"\n打包命令: {' '.join(cmd)}")
print("\n开始打包...")
result = subprocess.run(cmd, capture_output=True, text=True, cwd=work_dir)
print(f"打包输出(最后500字): {result.stdout[-500:]}")
print(f"打包错误(最后500字): {result.stderr[-500:]}")
print(f"返回码: {result.returncode}")
# 检查打包结果
dist_new = os.path.join(work_dir, 'dist_new')
if os.path.exists(dist_new):
    print(f"\n✅ 打包成功！dist_new目录存在")
    for item in os.listdir(dist_new):
        print(f"  {item}")
    # 检查exe
    exe_path = os.path.join(dist_new, '翡翠桌宠', '翡翠桌宠.exe')
    if os.path.exists(exe_path):
        print(f"\n✅ exe文件存在: {exe_path}")
        print(f"exe大小: {os.path.getsize(exe_path)} 字节")
    # 检查_internal目录中的Logo
    internal_dir = os.path.join(dist_new, '翡翠桌宠', '_internal')
    if os.path.exists(internal_dir):
        logo_in_internal = os.path.join(internal_dir, 'photo_2026-03-13_06-42-10.jpg')
        if os.path.exists(logo_in_internal):
            print(f"✅ Logo图片已包含在_internal目录中")
        else:
            print("⚠️ Logo图片不在_internal目录中")
            # 搜索logo位置
            for root, dirs, files in os.walk(dist_new):
                for f in files:
                    if 'photo' in f:
                        print(f"  找到: {os.path.join(root, f)}")
else:
    print("❌ 打包失败！dist_new目录不存在")