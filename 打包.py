import PyInstaller.__main__
import os

# 1. 配置信息
script_name = "1.py"  # 换成你原本那个游戏代码的文件名
exe_name = "植物大战僵尸（陈易象版）"
icon_path = r"D:\Study\没事编点小程序\游戏\PVZ\PVZ.ico"

# 2. 检查图标是否存在
if not os.path.exists(icon_path):
    print(f"警告：找不到图标文件 {icon_path}，将使用默认图标。")
    icon_param = []
else:
    icon_param = ["--icon", icon_path]

# 3. 执行打包
PyInstaller.__main__.run([
    script_name,                  # 主程序入口
    "--onefile",                  # 打包成单一文件
    "--noconsole",                # 不显示黑窗口
    "--name", exe_name,           # 生成的可执行文件名
    *icon_param,                  # 图标参数
    "--clean",                    # 打包前清理临时文件
])

print("\n--- 打包完成！请查看 dist 文件夹 ---")