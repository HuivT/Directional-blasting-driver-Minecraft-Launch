import os
import sys
import hashlib
import subprocess
import winreg
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

class MCLauncher:
    def __init__(self, root):
        self.root = root
        # 1. 优先初始化关键变量（避免属性未定义错误）
        self.java_path_var = tk.StringVar()  # 存储Java路径
        self.wallpaper_path = None           # 壁纸路径
        self.exe_dir = os.path.dirname(sys.argv[0])  # 启动器所在目录（关键：定位duy7）
        # 2. 初始化窗口与组件
        self.init_window()
        self.init_widgets()
        self.init_drag_resize()

    def init_window(self):
        """初始化无边框窗口（匹配原启动器尺寸）"""
        self.root.title("Minecraft 1.18.2 (DUY适配版)")
        self.root.overrideredirect(True)  # 保留无边框
        self.root.geometry("650x420")     # 适配新增控件的合理尺寸
        self.root.minsize(550, 380)       # 最小尺寸防止功能被遮挡
        # 背景标签（铺满窗口，用于显示壁纸）
        self.bg_label = tk.Label(self.root)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    def init_widgets(self):
        """初始化界面组件（按功能分区，保留原操作逻辑）"""
        # ---------------------- 1. 离线用户名区域（原功能保留） ----------------------
        self.user_label = tk.Label(
            self.root, text="离线用户名：", 
            bg="white", fg="black", font=("微软雅黑", 12)
        )
        self.user_label.place(x=40, y=70)  # 位置微调，避免遮挡
        self.user_entry = tk.Entry(
            self.root, font=("微软雅黑", 12), width=32,
            bd=2, relief=tk.SUNKEN
        )
        self.user_entry.place(x=160, y=70, height=35)
        # 默认提示文本（与DUY生成BAT中的用户名格式匹配）
        self.user_entry.insert(0, "请输入用户名（如Huiv，只得使用英文！）")
        # 点击清空提示
        self.user_entry.bind(
            "<FocusIn>", 
            lambda e: self.user_entry.delete(0, tk.END) 
            if self.user_entry.get() == "请输入用户名（如 999bmg）" 
            else None
        )

        # ---------------------- 2. Java 17 路径设置（核心功能保留） ----------------------
        self.java_title_label = tk.Label(
            self.root, text="Java 17 路径：", 
            bg="white", fg="black", font=("微软雅黑", 12, "bold")
        )
        self.java_title_label.place(x=40, y=140)
        # 路径显示框（不可编辑，仅展示，适配长路径）
        self.java_path_entry = tk.Entry(
            self.root, textvariable=self.java_path_var,
            font=("微软雅黑", 9), width=45, bd=2, relief=tk.SUNKEN,
            state=tk.DISABLED  # 禁止手动编辑，仅通过按钮修改
        )
        self.java_path_entry.place(x=40, y=180, height=32)
        # 自动查找按钮（优先匹配DUY常用Java路径）
        self.java_auto_btn = tk.Button(
            self.root, text="自动查找", font=("微软雅黑", 10),
            bg="#2E8B57", fg="white", bd=0, width=12, height=1,
            command=self.auto_find_java
        )
        self.java_auto_btn.place(x=500, y=180)
        # 手动选择按钮（支持自定义Java路径）
        self.java_manual_btn = tk.Button(
            self.root, text="手动选择", font=("微软雅黑", 10),
            bg="#4169E1", fg="white", bd=0, width=12, height=1,
            command=self.manual_select_java
        )
        self.java_manual_btn.place(x=500, y=220)

        # ---------------------- 3. 核心功能按钮（位置适配） ----------------------
        # 启动游戏按钮（突出显示，与DUY启动逻辑绑定）
        self.launch_btn = tk.Button(
            self.root, text="启动游戏 (Forge)", font=("微软雅黑", 12, "bold"),
            bg="#2E8B57", fg="white", bd=0, width=20, height=2,
            command=self.launch_game  # 关键：调用匹配DUY的启动逻辑
        )
        self.launch_btn.place(x=220, y=270)
        # 选择壁纸按钮（保留原功能）
        self.wallpaper_btn = tk.Button(
            self.root, text="选择壁纸", font=("微软雅黑", 10),
            bg="#4169E1", fg="white", bd=0, width=12, height=1,
            command=self.choose_wallpaper
        )
        self.wallpaper_btn.place(x=510, y=370)
        # 关闭按钮（保留原位置和样式）
        self.close_btn = tk.Button(
            self.root, text="×", font=("微软雅黑", 12, "bold"),
            bg="#DC143C", fg="white", bd=0, width=3, height=1,
            command=self.root.quit
        )
        self.close_btn.place(x=600, y=15)

    def init_drag_resize(self):
        """窗口拖动与拉伸（原功能保留，修复边界误触发）"""
        # 拖动功能
        self.drag_x = 0
        self.drag_y = 0
        self.root.bind("<ButtonPress-1>", self.on_drag_start)
        self.root.bind("<B1-Motion>", self.on_drag_move)
        # 拉伸功能（仅右下角20x20区域，避免与按钮冲突）
        self.resize_x = 0
        self.resize_y = 0
        self.root.bind("<ButtonPress-1>", self.on_resize_start, add="+")
        self.root.bind("<B1-Motion>", self.on_resize_move, add="+")

    # ---------------------- 窗口交互辅助函数（原逻辑保留） ----------------------
    def on_drag_start(self, event):
        if not (event.x > self.root.winfo_width() - 20 and event.y > self.root.winfo_height() - 20):
            self.drag_x = event.x
            self.drag_y = event.y

    def on_drag_move(self, event):
        if not (event.x > self.root.winfo_width() - 20 and event.y > self.root.winfo_height() - 20):
            new_x = self.root.winfo_x() + (event.x - self.drag_x)
            new_y = self.root.winfo_y() + (event.y - self.drag_y)
            self.root.geometry(f"+{new_x}+{new_y}")

    def on_resize_start(self, event):
        if event.x > self.root.winfo_width() - 20 and event.y > self.root.winfo_height() - 20:
            self.resize_x = event.x
            self.resize_y = event.y
            self.init_width = self.root.winfo_width()
            self.init_height = self.root.winfo_height()

    def on_resize_move(self, event):
        try:
            if event.x > self.root.winfo_width() - 20 and event.y > self.root.winfo_height() - 20:
                # 计算新尺寸（不小于最小尺寸）
                new_width = max(self.init_width + (event.x - self.resize_x), self.root.winfo_minsize()[0])
                new_height = max(self.init_height + (event.y - self.resize_y), self.root.winfo_minsize()[1])
                # 更新窗口尺寸（保持左上角位置不变）
                self.root.geometry(f"{new_width}x{new_height}+{self.root.winfo_x()}+{self.root.winfo_y()}")
                # 拉伸后同步更新壁纸
                if self.wallpaper_path:
                    self.set_wallpaper(self.wallpaper_path)
        except AttributeError:
            pass

    # ---------------------- 壁纸功能（原逻辑保留） ----------------------
    def choose_wallpaper(self):
        file_path = filedialog.askopenfilename(
            title="选择壁纸",
            filetypes=[("图片文件", "*.png;*.jpg;*.jpeg;*.bmp")],
            initialdir=os.path.expanduser("~\\Pictures")  # 初始目录：我的图片
        )
        if file_path:
            self.wallpaper_path = file_path
            self.set_wallpaper(file_path)

    def set_wallpaper(self, file_path):
        try:
            # 按窗口尺寸缩放图片（保持比例，避免变形）
            image = Image.open(file_path)
            window_width = self.root.winfo_width()
            window_height = self.root.winfo_height()
            image = image.resize((window_width, window_height), Image.Resampling.LANCZOS)
            # 转换为Tkinter支持的格式
            photo = ImageTk.PhotoImage(image)
            self.bg_label.config(image=photo)
            self.bg_label.image = photo  # 保留引用，防止垃圾回收
        except Exception as e:
            messagebox.showerror("壁纸错误", f"加载失败：{str(e)}")

    # ---------------------- Java路径查找（适配DUY常用路径） ----------------------
    def auto_find_java(self):
        """自动查找Java 17（优先匹配DUY生成BAT中的Zulu17路径）"""
        java_path = ""
        # 1. 优先查询DUY常用的Zulu17路径（你提供的BAT中使用的路径）
        zulu_paths = [
            r"C:\Program Files\zulu17.46.19-ca-jdk17.0.9\bin\java.exe",
            r"C:\Program Files\zulu17\bin\java.exe",
            r"D:\Program Files\zulu17.46.19-ca-jdk17.0.9\bin\java.exe"
        ]
        for path in zulu_paths:
            if os.path.exists(path):
                self.java_path_var.set(path)
                messagebox.showinfo("成功", f"找到DUY常用Java 17：\n{path}")
                return
        # 2. 查询注册表（64位→32位，兼容其他Java安装）
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\JavaSoft\JDK\17") as key:
                java_home = winreg.QueryValueEx(key, "JavaHome")[0]
                java_path = os.path.join(java_home, "bin", "java.exe")
                if os.path.exists(java_path):
                    self.java_path_var.set(java_path)
                    messagebox.showinfo("成功", f"注册表找到Java 17：\n{java_path}")
                    return
        except FileNotFoundError:
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Wow6432Node\JavaSoft\JDK\17") as key:
                java_home = winreg.QueryValueEx(key, "JavaHome")[0]
                java_path = os.path.join(java_home, "bin", "java.exe")
                if os.path.exists(java_path):
                    self.java_path_var.set(java_path)
                    messagebox.showinfo("成功", f"注册表找到Java 17（32位）：\n{java_path}")
                    return
        except FileNotFoundError:
            pass
        # 3. 遍历其他常见Java 17路径
        common_paths = [
            r"C:\Program Files\Eclipse Adoptium\jdk-17.0.9+9\bin\java.exe",
            r"C:\Program Files\AdoptOpenJDK\jdk-17\bin\java.exe",
            r"C:\Program Files\jdk-17\bin\java.exe",
            r"D:\Program Files\jdk-17\bin\java.exe"
        ]
        for path in common_paths:
            if os.path.exists(path):
                self.java_path_var.set(path)
                messagebox.showinfo("成功", f"常见路径找到Java 17：\n{path}")
                return
        # 4. 查找失败
        messagebox.showerror("失败", "未找到Java 17！请手动选择（路径示例：\nC:\\Program Files\\zulu17.46.19-ca-jdk17.0.9\\bin\\java.exe）")
        self.java_path_var.set("")

    def manual_select_java(self):
        """手动选择Java 17（强制验证版本，避免启动失败）"""
        java_path = filedialog.askopenfilename(
            title="选择Java 17的java.exe",
            filetypes=[("可执行文件", "java.exe"), ("所有文件", "*.*")],
            initialdir=r"C:\Program Files"  # 初始目录：常见Java安装位置
        )
        if java_path:
            try:
                # 执行java -version验证版本（版本信息输出到stderr，需捕获）
                result = subprocess.run(
                    [java_path, "-version"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=5
                )
                # 验证是否为Java 17（匹配17.x.x格式）
                if "17." in result.stderr:
                    self.java_path_var.set(java_path)
                    messagebox.showinfo("成功", f"已选择Java 17：\n{java_path}")
                else:
                    messagebox.showerror("版本错误", f"所选Java版本不是17！\n当前版本输出：{result.stderr[:50]}")
                    self.java_path_var.set("")
            except Exception as e:
                messagebox.showerror("选择错误", f"验证路径失败：{str(e)}")
                self.java_path_var.set("")

    # ---------------------- 核心：启动游戏（1:1匹配DUY生成的BAT逻辑） ----------------------
    def generate_offline_uuid(self, username):
        """生成离线UUID（与DUY离线登录逻辑一致）"""
        md5_hash = hashlib.md5(username.encode("utf-8")).hexdigest().upper()
        # 严格按Minecraft UUID格式拆分（8-4-4-4-12）
        return f"{md5_hash[:8]}-{md5_hash[8:12]}-{md5_hash[12:16]}-{md5_hash[16:20]}-{md5_hash[20:]}"

    def launch_game(self):
        """启动逻辑：完全复刻DUY BAT，分6步验证+生成启动脚本"""
        # ---------------------- 1. 验证用户名 ----------------------
        username = self.user_entry.get().strip()
        if not username or username == "请输入用户名（如 999bmg）":
            messagebox.showerror("输入错误", "请输入有效的离线用户名！（示例：999bmg）")
            return

        # ---------------------- 2. 验证Java路径 ----------------------
        java_path = self.java_path_var.get().strip()
        if not java_path or not os.path.exists(java_path):
            messagebox.showerror("Java错误", "请先通过【自动查找】或【手动选择】设置有效的Java 17路径！")
            return

        # ---------------------- 3. 验证duy7目录结构（关键：与DUY BAT完全一致） ----------------------
        # 定义路径（启动器所在目录下的duy7文件夹）
        self.mc_root = os.path.join(self.exe_dir, "duy7", ".minecraft")  # 游戏根目录
        self.pcl_dir = os.path.join(self.exe_dir, "duy7", "DUY")          # DUY辅助目录
        self.version_dir = os.path.join(self.mc_root, "versions", "18.2") # 版本目录
        self.natives_dir = os.path.join(self.version_dir, "18.2-natives") #  natives目录（Forge必需）
        
        # 检查关键目录/文件
        check_list = [
            (self.mc_root, f".minecraft目录缺失！\n路径：{self.mc_root}"),
            (self.pcl_dir, f"DUY目录缺失！\n路径：{self.pcl_dir}"),
            (os.path.join(self.pcl_dir, "JavaWrapper.jar"), f"JavaWrapper.jar缺失！\n路径：{self.pcl_dir}"),
            (self.version_dir, f"18.2版本目录缺失！\n路径：{self.version_dir}"),
            (os.path.join(self.version_dir, "18.2.jar"), f"18.2.jar缺失！\n路径：{self.version_dir}"),
            (self.natives_dir, f"18.2-natives目录缺失！\n路径：{self.natives_dir}")
        ]
        for path, err_msg in check_list:
            if not os.path.exists(path):
                messagebox.showerror("路径/文件缺失", err_msg)
                return

        # ---------------------- 4. 生成离线登录参数 ----------------------
        uuid = self.generate_offline_uuid(username)
        access_token = uuid  # 离线模式：UUID即AccessToken（与DUY一致）
        # 处理DUY BAT中的${clientid}和${auth_xuid}：离线模式用固定占位符（避免未定义错误）
        client_id = "00000000-0000-0000-0000-000000000000"
        auth_xuid = "0"

        # ---------------------- 5. 生成启动BAT（1:1复刻DUY BAT内容） ----------------------
        bat_path = os.path.join(self.exe_dir, "Duy7.bat")
        # 注意：以下内容完全复制你提供的BAT，仅替换动态变量（Java路径、用户名等）
        bat_content = f'''@echo off
title 启动 - 18.2
echo 游戏正在启动，请稍候。
set APPDATA="{self.mc_root}"
cd /D "{self.mc_root}"
"{java_path}" -XX:+UseG1GC -XX:-UseAdaptiveSizePolicy -XX:-OmitStackTraceInFastThrow -Dfml.ignoreInvalidMinecraftCertificates=True -Dfml.ignorePatchDiscrepancies=True -Dlog4j2.formatMsgNoLookups=true -XX:HeapDumpPath=MojangTricksIntelDriversForPerformance_javaw.exe_minecraft.exe.heapdump -Dos.name="Windows 10" -Dos.version=10.0 -Djava.library.path="{self.natives_dir}" -Dminecraft.launcher.brand=DUY -Dminecraft.launcher.version=340 -cp "{self.mc_root}\\libraries\\com\\mojang\\logging\\1.0.0\\logging-1.0.0.jar;{self.mc_root}\\libraries\\com\\mojang\\blocklist\\1.0.10\\blocklist-1.0.10.jar;{self.mc_root}\\libraries\\com\\mojang\\patchy\\2.2.10\\patchy-2.2.10.jar;{self.mc_root}\\libraries\\com\\github\\oshi\\oshi-core\\5.8.5\\oshi-core-5.8.5.jar;{self.mc_root}\\libraries\\net\\java\\dev\\jna\\jna\\5.10.0\\jna-5.10.0.jar;{self.mc_root}\\libraries\\net\\java\\dev\\jna\\jna-platform\\5.10.0\\jna-platform-5.10.0.jar;{self.mc_root}\\libraries\\org\\slf4j\\slf4j-api\\1.8.0-beta4\\slf4j-api-1.8.0-beta4.jar;{self.mc_root}\\libraries\\org\\apache\\logging\\log4j\\log4j-slf4j18-impl\\2.17.0\\log4j-slf4j18-impl-2.17.0.jar;{self.mc_root}\\libraries\\com\\ibm\\icu\\icu4j\\70.1\\icu4j-70.1.jar;{self.mc_root}\\libraries\\com\\mojang\\javabridge\\1.2.24\\javabridge-1.2.24.jar;{self.mc_root}\\libraries\\net\\sf\\jopt-simple\\jopt-simple\\5.0.4\\jopt-simple-5.0.4.jar;{self.mc_root}\\libraries\\io\\netty\\netty-all\\4.1.68.Final\\netty-all-4.1.68.Final.jar;{self.mc_root}\\libraries\\com\\google\\guava\\failureaccess\\1.0.1\\failureaccess-1.0.1.jar;{self.mc_root}\\libraries\\com\\google\\guava\\guava\\31.0.1-jre\\guava-31.0.1-jre.jar;{self.mc_root}\\libraries\\org\\apache\\commons\\commons-lang3\\3.12.0\\commons-lang3-3.12.0.jar;{self.mc_root}\\libraries\\commons-io\\commons-io\\2.11.0\\commons-io-2.11.0.jar;{self.mc_root}\\libraries\\commons-codec\\commons-codec\\1.15\\commons-codec-1.15.jar;{self.mc_root}\\libraries\\com\\mojang\\brigadier\\1.0.18\\brigadier-1.0.18.jar;{self.mc_root}\\libraries\\com\\mojang\\datafixerupper\\4.1.27\\datafixerupper-4.1.27.jar;{self.mc_root}\\libraries\\com\\google\\code\\gson\\gson\\2.8.9\\gson-2.8.9.jar;{self.mc_root}\\libraries\\com\\mojang\\authlib\\3.3.39\\authlib-3.3.39.jar;{self.mc_root}\\libraries\\org\\apache\\commons\\commons-compress\\1.21\\commons-compress-1.21.jar;{self.mc_root}\\libraries\\org\\apache\\httpcomponents\\httpclient\\4.5.13\\httpclient-4.5.13.jar;{self.mc_root}\\libraries\\commons-logging\\commons-logging\\1.2\\commons-logging-1.2.jar;{self.mc_root}\\libraries\\org\\apache\\httpcomponents\\httpcore\\4.4.14\\httpcore-4.4.14.jar;{self.mc_root}\\libraries\\it\\unimi\\dsi\\fastutil\\8.5.6\\fastutil-8.5.6.jar;{self.mc_root}\\libraries\\org\\apache\\logging\\log4j\\log4j-api\\2.17.0\\log4j-api-2.17.0.jar;{self.mc_root}\\libraries\\org\\apache\\logging\\log4j\\log4j-core\\2.17.0\\log4j-core-2.17.0.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl\\3.2.2\\lwjgl-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-jemalloc\\3.2.2\\lwjgl-jemalloc-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-openal\\3.2.2\\lwjgl-openal-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-opengl\\3.2.2\\lwjgl-opengl-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-glfw\\3.2.2\\lwjgl-glfw-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-stb\\3.2.2\\lwjgl-stb-3.2.2.jar;{self.mc_root}\\libraries\\org\\lwjgl\\lwjgl-tinyfd\\3.2.2\\lwjgl-tinyfd-3.2.2.jar;{self.mc_root}\\libraries\\com\\mojang\\text2speech\\1.12.4\\text2speech-1.12.4.jar;{self.mc_root}\\libraries\\cpw\\mods\\securejarhandler\\1.0.8\\securejarhandler-1.0.8.jar;{self.mc_root}\\libraries\\org\\ow2\\asm\\asm\\9.7\\asm-9.7.jar;{self.mc_root}\\libraries\\org\\ow2\\asm\\asm-commons\\9.7\\asm-commons-9.7.jar;{self.mc_root}\\libraries\\org\\ow2\\asm\\asm-tree\\9.7\\asm-tree-9.7.jar;{self.mc_root}\\libraries\\org\\ow2\\asm\\asm-util\\9.7\\asm-util-9.7.jar;{self.mc_root}\\libraries\\org\\ow2\\asm\\asm-analysis\\9.7\\asm-analysis-9.7.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\accesstransformers\\8.0.4\\accesstransformers-8.0.4.jar;{self.mc_root}\\libraries\\org\\antlr\\antlr4-runtime\\4.9.1\\antlr4-runtime-4.9.1.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\eventbus\\5.0.3\\eventbus-5.0.3.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\forgespi\\4.0.15-4.x\\forgespi-4.0.15-4.x.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\coremods\\5.0.1\\coremods-5.0.1.jar;{self.mc_root}\\libraries\\cpw\\mods\\modlauncher\\9.1.3\\modlauncher-9.1.3.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\unsafe\\0.2.0\\unsafe-0.2.0.jar;{self.mc_root}\\libraries\\com\\electronwill\\night-config\\core\\3.6.4\\core-3.6.4.jar;{self.mc_root}\\libraries\\com\\electronwill\\night-config\\toml\\3.6.4\\toml-3.6.4.jar;{self.mc_root}\\libraries\\org\\apache\\maven\\maven-artifact\\3.6.3\\maven-artifact-3.6.3.jar;{self.mc_root}\\libraries\\net\\jodah\\typetools\\0.8.3\\typetools-0.8.3.jar;{self.mc_root}\\libraries\\net\\minecrell\\terminalconsoleappender\\1.2.0\\terminalconsoleappender-1.2.0.jar;{self.mc_root}\\libraries\\org\\jline\\jline-reader\\3.12.1\\jline-reader-3.12.1.jar;{self.mc_root}\\libraries\\org\\jline\\jline-terminal\\3.12.1\\jline-terminal-3.12.1.jar;{self.mc_root}\\libraries\\org\\spongepowered\\mixin\\0.8.5\\mixin-0.8.5.jar;{self.mc_root}\\libraries\\org\\openjdk\\nashorn\\nashorn-core\\15.3\\nashorn-core-15.3.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\JarJarSelector\\0.3.19\\JarJarSelector-0.3.19.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\JarJarMetadata\\0.3.19\\JarJarMetadata-0.3.19.jar;{self.mc_root}\\libraries\\cpw\\mods\\bootstraplauncher\\1.0.0\\bootstraplauncher-1.0.0.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\JarJarFileSystems\\0.3.19\\JarJarFileSystems-0.3.19.jar;{self.mc_root}\\libraries\\net\\minecraftforge\\fmlloader\\1.18.2-40.2.21\\fmlloader-1.18.2-40.2.21.jar;{self.version_dir}\\18.2.jar" -Djava.net.preferIPv6Addresses=system -DignoreList=bootstraplauncher,securejarhandler,asm-commons,asm-util,asm-analysis,asm-tree,asm,JarJarFileSystems,client-extra,fmlcore,javafmllanguage,lowcodelanguage,mclanguage,forge-,18.2.jar -DmergeModules=jna-5.10.0.jar,jna-platform-5.10.0.jar,java-objc-bridge-1.0.0.jar -DlibraryDirectory="{self.mc_root}\\libraries" -p "{self.mc_root}\\libraries"/cpw/mods/bootstraplauncher/1.0.0/bootstraplauncher-1.0.0.jar;"{self.mc_root}\\libraries"/cpw/mods/securejarhandler/1.0.8/securejarhandler-1.0.8.jar;"{self.mc_root}\\libraries"/org/ow2/asm/asm-commons/9.7/asm-commons-9.7.jar;"{self.mc_root}\\libraries"/org/ow2/asm/asm-util/9.7/asm-util-9.7.jar;"{self.mc_root}\\libraries"/org/ow2/asm/asm-analysis/9.7/asm-analysis-9.7.jar;"{self.mc_root}\\libraries"/org/ow2/asm/asm-tree/9.7/asm-tree-9.7.jar;"{self.mc_root}\\libraries"/org/ow2/asm/asm/9.7/asm-9.7.jar;"{self.mc_root}\\libraries"/net/minecraftforge/JarJarFileSystems/0.3.19/JarJarFileSystems-0.3.19.jar --add-modules ALL-MODULE-PATH --add-opens java.base/java.util.jar=cpw.mods.securejarhandler --add-opens java.base/java.lang.invoke=cpw.mods.securejarhandler --add-exports java.base/sun.security.util=cpw.mods.securejarhandler --add-exports jdk.naming.dns/com.sun.jndi.dns=java.naming -Xmn552m -Xmx3686m --add-exports cpw.mods.bootstraplauncher/cpw.mods.bootstraplauncher=ALL-UNNAMED -Doolloo.jlw.tmpdir="{self.pcl_dir}" -jar "{self.pcl_dir}\\JavaWrapper.jar" cpw.mods.bootstraplauncher.BootstrapLauncher --username {username} --version 18.2 --gameDir "{self.version_dir}" --assetsDir "{self.mc_root}\\assets" --assetIndex 1.18 --uuid {uuid} --accessToken {access_token} --clientId {client_id} --xuid {auth_xuid} --userType msa --versionType DUY7 --width 873 --height 508 --launchTarget forgeclient --fml.forgeVersion 40.2.21 --fml.mcVersion 1.18.2 --fml.forgeGroup net.minecraftforge --fml.mcpVersion 20220404.173914
echo 游戏已退出。
pause
'''
        # 写入BAT文件（使用GBK编码，避免中文乱码，与DUY一致）
        with open(bat_path, "w", encoding="gbk") as f:
            f.write(bat_content)

        # ---------------------- 6. 运行BAT文件（显示控制台，便于排查错误） ----------------------
        try:
            subprocess.Popen(bat_path, creationflags=subprocess.CREATE_NEW_CONSOLE)
            messagebox.showinfo("启动成功", f"游戏已启动！\n启动脚本路径：{bat_path}\n请查看控制台窗口，若启动失败可直接双击BAT文件查看错误信息。")
        except Exception as e:
            messagebox.showerror("启动失败", f"运行BAT出错：{str(e)}\n可手动双击 {bat_path} 尝试启动并查看错误。")

# ---------------------- 程序入口 ----------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = MCLauncher(root)
    root.mainloop()
