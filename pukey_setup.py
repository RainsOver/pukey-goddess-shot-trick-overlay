# -*- coding: utf-8 -*-
"""PukeyOverlay 一键安装程序：安装 UE4SS + PukeyBridge，并把浮窗装到指定目录。"""
import os
import re
import shutil
import subprocess
import sys
import winreg

import tkinter as tk
from tkinter import filedialog, messagebox


def detect_ui_lang():
    try:
        import locale
        code = (locale.getdefaultlocale()[0] or "").lower()
        return "en" if code and not code.startswith("zh") else "zh"
    except Exception:
        return "zh"


LANG = os.environ.get("PUKEY_UI_LANG") or detect_ui_lang()

EN = {
    "酒诡助手 安装程序": "PukeyOverlay Setup",
    "酒诡助手 PukeyOverlay": "PukeyOverlay",
    "一键安装 UE4SS + PukeyBridge；浮窗安装位置可自选。更新时重新运行即可覆盖。":
        "Installs UE4SS + PukeyBridge; the overlay location is selectable. Re-run to update.",
    "游戏目录（Binaries\\Win64）": "Game folder (Binaries\\Win64)",
    "浮窗安装位置（默认：游戏目录下的 PukeyOverlay 文件夹）":
        "Overlay location (default: <game>\\PukeyOverlay)",
    "浏览": "Browse",
    "创建桌面快捷方式": "Create desktop shortcut",
    "安装完成后启动浮窗": "Launch overlay after install",
    "开始安装": "Install",
    "退出": "Exit",
    "检测到上次安装：路径已填好，点「开始安装」即可覆盖更新（保留浮窗设置）。":
        "Previous install found: paths prefilled. Click Install to update (settings are kept).",
    "提示：安装时请先关闭游戏；装好后从 Steam 正常启动游戏，再点桌面 PukeyOverlay 快捷方式。":
        "Close the game first. After installing, start the game from Steam, then launch the desktop PukeyOverlay shortcut.",
    "检测到旧版浮窗，将覆盖更新（overlay_config.json 的设置保留）":
        "Existing overlay found; updating (overlay_config.json is kept).",
    "复制 UE4SS 到游戏目录…": "Copying UE4SS into the game folder...",
    "启用 PukeyBridge 插件…": "Enabling the PukeyBridge mod...",
    "安装浮窗程序到：": "Installing overlay to: ",
    "⚠ 这个目录不可写：浮窗能运行，但拖动位置等设置无法保存，建议换到文档/桌面下。":
        "Warning: this folder is not writable. The overlay runs, but position/scale settings cannot be saved.",
    "创建桌面快捷方式…": "Creating desktop shortcut...",
    "启动浮窗…": "Launching overlay...",
    "完成！": "Done!",
    "这个目录里没有找到游戏主程序：\n": "Game executable not found in this folder:\n",
    "游戏正在运行，请先关闭游戏再安装。": "The game is running. Close it before installing.",
    "安装包数据不完整（缺少 payload），请重新下载。":
        "Installer payload is missing. Please download the package again.",
    "无法写入游戏目录：文件可能被占用（游戏没关干净）或需要管理员权限。":
        "Cannot write to the game folder: files are in use or administrator rights are required.",
    "没有写入权限。请右键本程序 →「以管理员身份运行」后重试。":
        "Permission denied. Right-click this program and choose \"Run as administrator\".",
    "安装失败：\n": "Install failed:\n",
    "安装完成！\n\n浮窗位置：\n": "Done!\n\nOverlay:\n",
    "\\n桌面快捷方式：\\n": "\nDesktop shortcut:\n",
    "\n桌面快捷方式：\n": "\nDesktop shortcut:\n",
    "\\n\\n现在打开游戏，进对局后浮窗会自动贴上去。":
        "\n\nNow start the game; the overlay will attach automatically.",
    "\n\n现在打开游戏，进对局后浮窗会自动贴上去。":
        "\n\nNow start the game; the overlay will attach automatically.",
    "请先选择游戏目录。": "Please choose the game folder first.",
}


def TR(s):
    return EN.get(s, s) if LANG == "en" else s


if LANG == "en":
    _Label, _Button, _Check = tk.Label, tk.Button, tk.Checkbutton

    def _mk(widget):
        def make(*a, **kw):
            if isinstance(kw.get("text"), str):
                kw["text"] = TR(kw["text"])
            return widget(*a, **kw)
        return make

    tk.Label, tk.Button, tk.Checkbutton = _mk(_Label), _mk(_Button), _mk(_Check)
    _info, _err, _warn = messagebox.showinfo, messagebox.showerror, messagebox.showwarning

    def _wrap(fn):
        def g(title, message, **kw):
            return fn(TR(title), TR(message), **kw)
        return g

    messagebox.showinfo, messagebox.showerror, messagebox.showwarning = _wrap(_info), _wrap(_err), _wrap(_warn)

APP_TITLE = TR("酒诡助手 安装程序")
APP_VERSION = "v1.8.6"
GAME_EXE = "PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"
GAME_SUB = os.path.join("PUKEY_GODDESS_SHOT_TRICK", "PUKEY_GODDESS_SHOT_TRICK", "Binaries", "Win64")
APP_FOLDER = "PukeyOverlay"
INSTALL_RECORD = os.path.join(os.environ.get("LOCALAPPDATA", ""), "PukeyOverlay", "install.json")

BG = "#1e1a22"
BG2 = "#2a2430"
FG = "#f2e9f4"
DIM = "#a99bb0"
ACCENT = "#ff4f9a"

FONT = ("Microsoft YaHei UI", 10)
FONT_S = ("Microsoft YaHei UI", 9)
FONT_B = ("Microsoft YaHei UI", 12, "bold")


def res_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


def find_steam_libraries():
    libs = []
    paths = []
    for root, key in (
        (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam"),
    ):
        try:
            with winreg.OpenKey(root, key) as k:
                p = winreg.QueryValueEx(k, "SteamPath")[0]
                paths.append(p)
        except OSError:
            pass
    for sp in paths:
        sp = sp.replace("/", "\\")
        if sp not in libs:
            libs.append(sp)
        vdf = os.path.join(sp, "steamapps", "libraryfolders.vdf")
        try:
            with open(vdf, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            for m in re.finditer(r'"path"\s+"([^"]+)"', text):
                p = m.group(1).replace("\\\\", "\\")
                if p not in libs:
                    libs.append(p)
        except OSError:
            pass
    return libs


def detect_game_win():
    for lib in find_steam_libraries():
        cand = os.path.join(lib, "steamapps", "common", GAME_SUB)
        if os.path.exists(os.path.join(cand, GAME_EXE)):
            return cand
    for p in (
        r"C:\Program Files (x86)\Steam",
        r"D:\Steam",
        r"D:\SteamLibrary",
        r"E:\Steam",
        r"E:\SteamLibrary",
    ):
        cand = os.path.join(os.path.join(p, "steamapps", "common", GAME_SUB))
        if os.path.exists(os.path.join(cand, GAME_EXE)):
            return cand
    return ""


def default_app_dir(game_win):
    game_win = (game_win or "").strip().strip('"')
    if not game_win:
        return ""
    return os.path.join(os.path.normpath(game_win), APP_FOLDER)


def is_writable(path):
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".pukey_write_test")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("x")
        os.remove(probe)
        return True
    except Exception:
        return False


def make_shortcut(target, workdir, icon=None):
    desktop = os.path.join(os.environ["USERPROFILE"], "Desktop")
    lnk = os.path.join(desktop, "PukeyOverlay.lnk")
    icon = icon or target
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{lnk}');"
        "$s.TargetPath='{target}';$s.WorkingDirectory='{wd}';"
        "$s.IconLocation='{icon},0';$s.Description='酒诡助手 PukeyOverlay';$s.Save()"
    ).format(lnk=lnk, target=target, wd=workdir, icon=icon)
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                   check=True, capture_output=True)
    return lnk


def load_install_record():
    try:
        import json
        with open(INSTALL_RECORD, "r", encoding="utf-8") as f:
            data = json.load(f) or {}
        game = data.get("game_win") or ""
        app = data.get("app_dir") or ""
        if game and os.path.exists(os.path.join(game, GAME_EXE)):
            return game, app
    except Exception:
        pass
    return "", ""


def save_install_record(game_win, app_dir):
    try:
        import json
        os.makedirs(os.path.dirname(INSTALL_RECORD), exist_ok=True)
        with open(INSTALL_RECORD, "w", encoding="utf-8") as f:
            json.dump({"game_win": game_win, "app_dir": app_dir}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def install(game_win, app_dir=None, make_lnk=True, launch=True, log=print):
    game_win = os.path.normpath((game_win or "").strip().strip('"'))
    if not os.path.exists(os.path.join(game_win, GAME_EXE)):
        raise RuntimeError(TR("这个目录里没有找到游戏主程序：\n") + os.path.join(game_win, GAME_EXE))
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + GAME_EXE],
                             capture_output=True, text=True).stdout
        # tasklist 会把长进程名截断成 PUKEY_GODDESS_SHOT_TRICK-
        if "PUKEY_GODDESS_SHOT_TRICK-" in out.upper():
            raise RuntimeError("游戏正在运行，请先关闭游戏再安装。")
    except FileNotFoundError:
        pass

    app_dir = (app_dir or "").strip().strip('"') or default_app_dir(game_win)
    app_dir = os.path.normpath(app_dir)
    if os.path.exists(os.path.join(app_dir, "PukeyOverlay.exe")):
        log("检测到旧版浮窗，将覆盖更新（overlay_config.json 的设置保留）")

    payload = res_path("payload")
    src_game = os.path.join(payload, "game")
    if not os.path.isdir(src_game):
        raise RuntimeError("安装包数据不完整（缺少 payload），请重新下载。")

    # 1. UE4SS（dwmapi.dll + ue4ss 文件夹）
    log("复制 UE4SS 到游戏目录…")
    try:
        shutil.copy2(os.path.join(src_game, "dwmapi.dll"), os.path.join(game_win, "dwmapi.dll"))
    except PermissionError:
        raise RuntimeError("无法写入游戏目录：文件可能被占用（游戏没关干净）或需要管理员权限。")
    src_ue = os.path.join(src_game, "ue4ss")
    dst_ue = os.path.join(game_win, "ue4ss")
    for root, _dirs, files in os.walk(src_ue):
        rel = os.path.relpath(root, src_ue)
        dst_dir = dst_ue if rel == "." else os.path.join(dst_ue, rel)
        os.makedirs(dst_dir, exist_ok=True)
        for name in files:
            if name == "UE4SS-settings.ini" and os.path.exists(os.path.join(dst_dir, name)):
                continue  # 保留用户已有设置
            shutil.copy2(os.path.join(root, name), os.path.join(dst_dir, name))

    # 2. 启用 PukeyBridge
    log("启用 PukeyBridge 插件…")
    mods_txt = os.path.join(dst_ue, "Mods", "mods.txt")
    os.makedirs(os.path.dirname(mods_txt), exist_ok=True)
    with open(mods_txt, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("; PukeyOverlay: 只启用键位与桥接插件\n")
        f.write("Keybinds : 1\n")
        f.write("PukeyBridge : 1\n")

    # 3. 浮窗放到用户选定目录
    log(TR("安装浮窗程序到：") + app_dir)
    os.makedirs(app_dir, exist_ok=True)
    app_exe = os.path.join(app_dir, "PukeyOverlay.exe")
    shutil.copy2(os.path.join(payload, "PukeyOverlay.exe"), app_exe)
    lang_src = os.path.join(payload, "lang")
    if os.path.isdir(lang_src):
        shutil.copytree(lang_src, os.path.join(app_dir, "lang"), dirs_exist_ok=True)
    if not is_writable(app_dir):
        log("⚠ 这个目录不可写：浮窗能运行，但拖动位置等设置无法保存，建议换到文档/桌面下。")

    # 4. 桌面快捷方式
    lnk = ""
    if make_lnk:
        log("创建桌面快捷方式…")
        lnk = make_shortcut(app_exe, app_dir)

    # 5. 启动
    if launch:
        log("启动浮窗…")
        subprocess.Popen([app_exe], cwd=app_dir)

    save_install_record(game_win, app_dir)
    log("完成！")
    return app_exe, lnk


class Setup(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.configure(bg=BG)
        self.geometry("580x470")
        self.resizable(False, False)
        try:
            self.iconbitmap(res_path("pukey.ico"))
        except Exception:
            pass

        rec_game, rec_app = load_install_record()
        start_game = rec_game or detect_game_win()

        tk.Label(self, text=TR("酒诡助手 PukeyOverlay") + " " + APP_VERSION, bg=BG, fg=FG, font=FONT_B).pack(anchor="w", padx=18, pady=(14, 2))
        tk.Label(self, text="一键安装 UE4SS + PukeyBridge；浮窗安装位置可自选。更新时重新运行即可覆盖。",
                 bg=BG, fg=DIM, font=FONT_S).pack(anchor="w", padx=18)

        # 游戏目录
        box1 = tk.Frame(self, bg=BG2, padx=10, pady=6)
        box1.pack(fill="x", padx=18, pady=(10, 4))
        tk.Label(box1, text="游戏目录（Binaries\\Win64）", bg=BG2, fg=DIM, font=FONT_S).pack(anchor="w")
        row1 = tk.Frame(box1, bg=BG2)
        row1.pack(fill="x", pady=(3, 0))
        self.var_path = tk.StringVar(value=start_game)
        tk.Entry(row1, textvariable=self.var_path, bg="#3a3340", fg=FG, insertbackground=FG,
                 relief="flat", font=FONT_S).pack(side="left", fill="x", expand=True, ipady=4)
        tk.Button(row1, text="浏览", command=self.browse_game, bg="#4a4152", fg=FG, relief="flat",
                  font=FONT_S, padx=10).pack(side="left", padx=(6, 0))

        # 浮窗目录
        box2 = tk.Frame(self, bg=BG2, padx=10, pady=6)
        box2.pack(fill="x", padx=18, pady=(4, 4))
        tk.Label(box2, text="浮窗安装位置（默认：游戏目录下的 PukeyOverlay 文件夹）",
                 bg=BG2, fg=DIM, font=FONT_S).pack(anchor="w")
        row2 = tk.Frame(box2, bg=BG2)
        row2.pack(fill="x", pady=(3, 0))
        self.var_app = tk.StringVar(value=rec_app or default_app_dir(start_game))
        self.app_entry = tk.Entry(row2, textvariable=self.var_app, bg="#3a3340", fg=FG,
                                  insertbackground=FG, relief="flat", font=FONT_S)
        self.app_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.app_entry.bind("<KeyRelease>", self._mark_app_edited)
        tk.Button(row2, text="浏览", command=self.browse_app, bg="#4a4152", fg=FG, relief="flat",
                  font=FONT_S, padx=10).pack(side="left", padx=(6, 0))
        self.var_path.trace_add("write", self._on_game_changed)

        opts = tk.Frame(self, bg=BG)
        opts.pack(fill="x", padx=18)
        self.var_lnk = tk.BooleanVar(value=True)
        self.var_launch = tk.BooleanVar(value=True)
        tk.Checkbutton(opts, text="创建桌面快捷方式", variable=self.var_lnk, bg=BG, fg=FG,
                       selectcolor=BG2, activebackground=BG, activeforeground=FG, font=FONT_S).pack(side="left")
        tk.Checkbutton(opts, text="安装完成后启动浮窗", variable=self.var_launch, bg=BG, fg=FG,
                       selectcolor=BG2, activebackground=BG, activeforeground=FG, font=FONT_S).pack(side="left", padx=(16, 0))

        btns = tk.Frame(self, bg=BG)
        btns.pack(fill="x", padx=18, pady=8)
        self.btn = tk.Button(btns, text="开始安装", command=self.do_install, bg=ACCENT, fg="white",
                             relief="flat", font=("Microsoft YaHei UI", 10, "bold"), padx=18, pady=6)
        self.btn.pack(side="left")
        tk.Button(btns, text="退出", command=self.destroy, bg="#4a4152", fg=FG, relief="flat",
                  font=FONT_S, padx=14, pady=6).pack(side="left", padx=(8, 0))

        self.log = tk.Text(self, height=7, bg="#241f29", fg=DIM, relief="flat", font=("Consolas", 9),
                           insertbackground=FG, state="disabled")
        self.log.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        self._app_edited = bool(rec_app)
        if rec_game:
            self.write("检测到上次安装：路径已填好，点「开始安装」即可覆盖更新（保留浮窗设置）。")
        self.write("提示：安装时请先关闭游戏；装好后从 Steam 正常启动游戏，再点桌面 PukeyOverlay 快捷方式。")

    def write(self, msg):
        msg = TR(msg)
        self.log.configure(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")
        self.update_idletasks()

    def _mark_app_edited(self, _event=None):
        self._app_edited = True

    def _on_game_changed(self, *_args):
        if not self._app_edited:
            self.var_app.set(default_app_dir(self.var_path.get()))

    def browse_game(self):
        p = filedialog.askdirectory(title="选择游戏 Binaries\\Win64 目录")
        if p:
            self.var_path.set(os.path.normpath(p))

    def browse_app(self):
        p = filedialog.askdirectory(title="选择浮窗安装目录")
        if p:
            self.var_app.set(os.path.normpath(p))
            self._app_edited = True

    def do_install(self):
        path = self.var_path.get().strip().strip('"')
        if not path:
            messagebox.showwarning(APP_TITLE, "请先选择游戏目录。")
            return
        app = self.var_app.get().strip().strip('"')
        self.btn.configure(state="disabled")
        try:
            app_exe, lnk = install(path, app, bool(self.var_lnk.get()), bool(self.var_launch.get()), self.write)
            msg = TR("安装完成！\n\n浮窗位置：\n{}\n").format(app_exe)
            if lnk:
                msg += TR("\n桌面快捷方式：\n{}").format(lnk)
            msg += TR("\n\n现在打开游戏，进对局后浮窗会自动贴上去。")
            messagebox.showinfo(APP_TITLE, msg)
        except PermissionError:
            messagebox.showerror(APP_TITLE, "没有写入权限。请右键本程序 →「以管理员身份运行」后重试。")
        except Exception as e:
            messagebox.showerror(APP_TITLE, TR("安装失败：\n") + str(e))
        finally:
            self.btn.configure(state="normal")


if __name__ == "__main__":
    Setup().mainloop()
