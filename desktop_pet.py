"""
电脑桌宠APP - 精修版v3
功能：桌面悬浮、拖拽移动、点击互动、表情变化、右键菜单、呼吸动画、动态光效
修复：opacity默认值(0→1)、配置路径兼容、启动提示显示Logo
"""
import sys
import os
import random
import json
import tkinter as tk
from tkinter import messagebox, colorchooser
from PIL import Image, ImageTk, ImageDraw
from PIL import ImageFilter, ImageEnhance

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

def get_asset_path(filename):
    if getattr(sys, 'frozen', False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, filename)

APP_DIR = get_app_dir()
PHOTO_PATH = get_asset_path('photo_2026-03-13_06-42-10.jpg')
CONFIG_FILE = os.path.join(APP_DIR, 'pet_config.json')

DEFAULT_CONFIG = {
    'window_width': 220,
    'window_height': 220,
    'stay_on_top': True,
    'animation_enabled': True,
    'click_sound': True,
    'pet_name': '我的桌宠',
    'auto_walk': True,
    'auto_walk_interval': 6000,
    'opacity': 1.0,
    'theme_color': '#667eea',
}

def _create_round_rect(canvas, x1, y1, x2, y2, radius=10, **kwargs):
    points = [x1+radius,y1,x2-radius,y1,x2,y1,x2,y1+radius,x2,y2-radius,x2,y2,
              x2-radius,y2,x1+radius,y2,x1,y2,x1,y2-radius,x1,y1+radius,x1,y1]
    return canvas.create_polygon(points, smooth=True, **kwargs)

tk.Canvas.create_round_rect = _create_round_rect

class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('我的桌宠')
        self.config = self.load_config()
        self.setup_window()
        self.photo_image = self.load_photo()
        if not self.photo_image:
            img = Image.new('RGBA', (200, 200), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.ellipse((10, 10, 190, 190), fill='#667eea', outline='#764ba2', width=3)
            self.photo_image = ImageTk.PhotoImage(img)
        self.frames = self.create_animation_frames()
        self.current_frame = 0
        self.anim_direction = 1
        self.setup_ui()
        self.bind_events()
        if self.config.get('animation_enabled', True):
            self.animate_smooth()
        if self.config.get('auto_walk', True):
            self.schedule_auto_walk()
        self.show_startup_tip()

    def load_config(self):
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    if loaded.get('opacity', 1.0) <= 0.1:
                        loaded['opacity'] = 1.0
                    return {**DEFAULT_CONFIG, **loaded}
        except Exception:
            pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def setup_window(self):
        w = self.config['window_width']
        h = self.config['window_height']
        self.root.geometry(f"{w}x{h}")
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', self.config.get('stay_on_top', True))
        self.root.attributes('-transparentcolor', '#010101')
        self.root.configure(bg='#010101')
        opacity = self.config.get('opacity', 1.0)
        self.root.attributes('-alpha', opacity)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = random.randint(0, screen_w - w - 50)
        y = random.randint(0, screen_h - h - 50)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def load_photo(self):
        try:
            if not os.path.exists(PHOTO_PATH):
                print(f'照片不存在: {PHOTO_PATH}')
                return None
            img = Image.open(PHOTO_PATH).convert('RGBA')
            size = min(img.size)
            img = img.crop(((img.width-size)//2,(img.height-size)//2,(img.width+size)//2,(img.height+size)//2))
            img = img.resize((180, 180), Image.LANCZOS)
            mask = Image.new('L', (180, 180), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, 180, 180), fill=255)
            result = Image.new('RGBA', (180, 180), (0, 0, 0, 0))
            result.paste(img, (0, 0), mask)
            canvas_size = 200
            final = Image.new('RGBA', (canvas_size, canvas_size), (0, 0, 0, 0))
            glow = Image.new('RGBA', (canvas_size, canvas_size), (0, 0, 0, 0))
            glow_draw = ImageDraw.Draw(glow)
            glow_draw.ellipse((2,2,canvas_size-2,canvas_size-2), outline='#667eea', width=5)
            glow_draw.ellipse((5,5,canvas_size-5,canvas_size-5), outline='#764ba2', width=2)
            glow = glow.filter(ImageFilter.GaussianBlur(radius=3))
            final = Image.alpha_composite(final, glow)
            final.paste(result, (10, 10), result)
            border = Image.new('RGBA', (canvas_size, canvas_size), (0, 0, 0, 0))
            border_draw = ImageDraw.Draw(border)
            border_draw.ellipse((6,6,canvas_size-6,canvas_size-6), outline='#667eea', width=2)
            final = Image.alpha_composite(final, border)
            return ImageTk.PhotoImage(final)
        except Exception as e:
            print(f'加载照片失败: {e}')
            return None

    def create_animation_frames(self):
        frames = []
        try:
            if not os.path.exists(PHOTO_PATH):
                return frames
            base_img = Image.open(PHOTO_PATH).convert('RGBA')
            size = min(base_img.size)
            base_img = base_img.crop(((base_img.width-size)//2,(base_img.height-size)//2,(base_img.width+size)//2,(base_img.height+size)//2))
            base_img = base_img.resize((180, 180), Image.LANCZOS)
            scales = [0.95, 0.97, 1.0, 0.97, 0.95]
            for scale in scales:
                frames.append(self._make_circular_frame(base_img, scale))
        except Exception as e:
            print(f'创建动画帧失败: {e}')
        return frames

    def _make_circular_frame(self, img, scale):
        w = self.config['window_width']
        h = self.config['window_height']
        new_size = int(180 * scale)
        scaled = img.resize((new_size, new_size), Image.LANCZOS)
        mask = Image.new('L', (new_size, new_size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, new_size, new_size), fill=255)
        result = Image.new('RGBA', (new_size, new_size), (0, 0, 0, 0))
        result.paste(scaled, (0, 0), mask)
        canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        offset_x = (w - new_size) // 2
        offset_y = (h - new_size) // 2
        canvas.paste(result, (offset_x, offset_y), result)
        glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)
        cx, cy = w // 2, h // 2
        r = new_size // 2 + 4
        glow_draw.ellipse((cx-r,cy-r,cx+r,cy+r), outline='#667eea', width=2)
        glow = glow.filter(ImageFilter.GaussianBlur(radius=2))
        canvas = Image.alpha_composite(canvas, glow)
        return ImageTk.PhotoImage(canvas)

    def setup_ui(self):
        w = self.config['window_width']
        h = self.config['window_height']
        self.canvas = tk.Canvas(self.root, width=w, height=h, bg='#010101', highlightthickness=0, bd=0)
        self.canvas.pack()
        if self.photo_image:
            self.canvas.create_image(w//2, h//2, image=self.photo_image, anchor='center', tags='pet_image')
        self.name_label = self.canvas.create_text(w//2, h-15, text=self.config.get('pet_name','我的桌宠'), fill='#667eea', font=('微软雅黑',9,'bold'), anchor='center', tags='pet_name')

    def bind_events(self):
        self.canvas.bind('<Button-1>', self.on_drag_start)
        self.canvas.bind('<B1-Motion>', self.on_drag_motion)
        self.canvas.bind('<ButtonRelease-1>', self.on_drag_end)
        self.canvas.bind('<Double-Button-1>', self.on_double_click)
        self.canvas.bind('<Button-3>', self.show_context_menu)
        self.canvas.bind('<MouseWheel>', self.on_scroll)
        self.canvas.bind('<Enter>', self.on_hover)
        self.canvas.bind('<Leave>', self.on_leave)

    def on_drag_start(self, event):
        self.drag_x = event.x
        self.drag_y = event.y
    def on_drag_motion(self, event):
        x = self.root.winfo_x() + event.x - self.drag_x
        y = self.root.winfo_y() + event.y - self.drag_y
        self.root.geometry(f"+{x}+{y}")
    def on_drag_end(self, event):
        pass
    def on_double_click(self, event):
        self.show_settings_dialog()

    def show_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label='✨ 互动一下', command=self.show_speech_bubble)
        menu.add_separator()
        menu.add_command(label='⚙️ 设置', command=self.show_settings_dialog)
        menu.add_command(label='🎨 主题', command=self.change_theme)
        menu.add_separator()
        menu.add_command(label='📌 置顶', command=self.toggle_topmost)
        menu.add_command(label='👁️ 隐藏', command=self.hide_pet)
        menu.add_separator()
        menu.add_command(label='❌ 退出', command=self.quit_pet)
        menu.tk_popup(event.x_root, event.y_root)

    def on_scroll(self, event):
        w = self.config['window_width']
        h = self.config['window_height']
        delta = event.delta // 120
        new_w = max(100, min(400, w + delta * 10))
        new_h = max(100, min(400, h + delta * 10))
        self.config['window_width'] = new_w
        self.config['window_height'] = new_h
        self.root.geometry(f"{new_w}x{new_h}")
        self.save_config()
        self.photo_image = self.load_photo()
        self.setup_ui()

    def on_hover(self, event):
        self.show_tip('👋 点击互动 | 双击设置 | 右键菜单')
    def on_leave(self, event):
        self.destroy_tip()

    def show_speech_bubble(self):
        self.destroy_bubble()
        w = self.config['window_width']
        self.bubble = tk.Toplevel(self.root)
        self.bubble.overrideredirect(True)
        self.bubble.attributes('-topmost', True)
        self.bubble.attributes('-transparentcolor', '#010101')
        self.bubble.configure(bg='#010101')
        pet_x = self.root.winfo_x()
        pet_y = self.root.winfo_y()
        messages = ['你好呀~','今天开心吗？','摸摸我~','哼哼~','想我了？','我在这里！','别走~','陪我玩~','好无聊...','嘿嘿~','主人好~','喜欢你~']
        msg = random.choice(messages)
        bubble_canvas = tk.Canvas(self.bubble, width=150, height=42, bg='#010101', highlightthickness=0)
        bubble_canvas.pack()
        bubble_canvas.create_round_rect(5,5,145,37, fill='#667eea', outline='#2d3748', width=1, radius=10)
        bubble_canvas.create_text(75, 21, text=msg, fill='white', font=('微软雅黑', 10))
        self.bubble.geometry(f"150x42+{pet_x+w//2-75}+{pet_y-50}")
        self.bubble.after(3000, self.destroy_bubble)

    def destroy_bubble(self):
        if hasattr(self, 'bubble') and self.bubble:
            try: self.bubble.destroy()
            except: pass
            self.bubble = None

    def animate_smooth(self):
        if not self.frames:
            self.root.after(100, self.animate_smooth)
            return
        self.current_frame += self.anim_direction
        if self.current_frame >= len(self.frames) - 1:
            self.anim_direction = -1
        elif self.current_frame <= 0:
            self.anim_direction = 1
        try:
            self.canvas.delete('pet_image')
            self.canvas.create_image(self.config['window_width']//2, self.config['window_height']//2, image=self.frames[self.current_frame], anchor='center', tags='pet_image')
        except: pass
        self.root.after(150, self.animate_smooth)

    def schedule_auto_walk(self):
        if self.config.get('auto_walk', True):
            w = self.config['window_width']
            h = self.config['window_height']
            screen_w = self.root.winfo_screenwidth()
            screen_h = self.root.winfo_screenheight()
            target_x = random.randint(0, screen_w - w)
            target_y = random.randint(50, screen_h - h - 50)
            self.smooth_move(target_x, target_y)
        interval = self.config.get('auto_walk_interval', 6000)
        self.root.after(interval, self.schedule_auto_walk)

    def smooth_move(self, target_x, target_y, steps=25):
        current_x = self.root.winfo_x()
        current_y = self.root.winfo_y()
        step_x = (target_x - current_x) / steps
        step_y = (target_y - current_y) / steps
        for i in range(1, steps + 1):
            x = int(current_x + step_x * i)
            y = int(current_y + step_y * i)
            self.root.after(i * 20, lambda x=x, y=y: self.root.geometry(f"+{x}+{y}"))

    def show_startup_tip(self):
        tip = tk.Toplevel(self.root)
        tip.overrideredirect(True)
        tip.attributes('-topmost', True)
        tip.attributes('-transparentcolor', '#010101')
        tip.configure(bg='#010101')
        pet_x = self.root.winfo_x()
        pet_y = self.root.winfo_y()
        w = self.config['window_width']
        canvas = tk.Canvas(tip, width=300, height=150, bg='#010101', highlightthickness=0)
        canvas.pack()
        canvas.create_round_rect(10,10,290,140, fill='#667eea', radius=15)
        try:
            if os.path.exists(PHOTO_PATH):
                mini_img = Image.open(PHOTO_PATH).convert('RGBA')
                sz = min(mini_img.size)
                mini_img = mini_img.crop(((mini_img.width-sz)//2,(mini_img.height-sz)//2,(mini_img.width+sz)//2,(mini_img.height+sz)//2))
                mini_img = mini_img.resize((40, 40), Image.LANCZOS)
                mask = Image.new('L', (40, 40), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0,0,40,40), fill=255)
                result = Image.new('RGBA', (40, 40), (0,0,0,0))
                result.paste(mini_img, (0,0), mask)
                self.tip_mini_photo = ImageTk.PhotoImage(result)
                canvas.create_image(35, 35, image=self.tip_mini_photo, anchor='center')
        except: pass
        canvas.create_text(170, 40, text='🐾 桌宠已启动！', fill='white', font=('微软雅黑', 14, 'bold'))
        canvas.create_text(170, 70, text='双击打开设置', fill='#e2e8f0', font=('微软雅黑', 10))
        canvas.create_text(170, 95, text='右键查看更多功能', fill='#e2e8f0', font=('微软雅黑', 9))
        tip.geometry(f"300x150+{pet_x+w//2-150}+{pet_y-160}")
        tip.after(5000, tip.destroy)

    def show_settings_dialog(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title('⚙️ 桌宠设置')
        settings_win.geometry('350x420')
        settings_win.attributes('-topmost', True)
        settings_win.configure(bg='#667eea')
        tk.Label(settings_win, text='宠物名称:', bg='#667eea', fg='white', font=('微软雅黑', 10)).pack(pady=(15,5))
        name_var = tk.StringVar(value=self.config.get('pet_name','我的桌宠'))
        tk.Entry(settings_win, textvariable=name_var, font=('微软雅黑', 10)).pack(pady=5)
        tk.Label(settings_win, text='透明度:', bg='#667eea', fg='white', font=('微软雅黑', 10)).pack(pady=(10,5))
        opacity_var = tk.DoubleVar(value=self.config.get('opacity', 1.0))
        tk.Scale(settings_win, from_=0.3, to=1.0, resolution=0.1, orient='horizontal', variable=opacity_var, bg='#667eea', fg='white', troughcolor='#2d3748').pack(pady=5)
        topmost_var = tk.BooleanVar(value=self.config.get('stay_on_top', True))
        tk.Checkbutton(settings_win, text='窗口置顶', variable=topmost_var, bg='#667eea', fg='white', selectcolor='#2d3748', font=('微软雅黑', 10)).pack(pady=5)
        anim_var = tk.BooleanVar(value=self.config.get('animation_enabled', True))
        tk.Checkbutton(settings_win, text='呼吸动画', variable=anim_var, bg='#667eea', fg='white', selectcolor='#2d3748', font=('微软雅黑', 10)).pack(pady=5)
        walk_var = tk.BooleanVar(value=self.config.get('auto_walk', True))
        tk.Checkbutton(settings_win, text='自动走动', variable=walk_var, bg='#667eea', fg='white', selectcolor='#2d3748', font=('微软雅黑', 10)).pack(pady=5)
        def save_settings():
            self.config['pet_name'] = name_var.get()
            self.config['opacity'] = opacity_var.get()
            self.config['stay_on_top'] = topmost_var.get()
            self.config['animation_enabled'] = anim_var.get()
            self.config['auto_walk'] = walk_var.get()
            self.root.attributes('-topmost', topmost_var.get())
            self.root.attributes('-alpha', opacity_var.get())
            self.save_config()
            messagebox.showinfo('提示', '设置已保存成功！')
            settings_win.destroy()
        tk.Button(settings_win, text='💾 保存设置', command=save_settings, bg='#2d3748', fg='white', font=('微软雅黑', 12, 'bold'), relief='flat', padx=20, pady=10).pack(pady=20)
        tk.Button(settings_win, text='选择主题颜色', command=self.change_theme, bg='#764ba2', fg='white', font=('微软雅黑', 10), relief='flat', padx=15, pady=5).pack(pady=5)

    def change_theme(self):
        color = colorchooser.askcolor(initialcolor=self.config.get('theme_color','#667eea'), title='选择主题颜色')
        if color[1]:
            self.config['theme_color'] = color[1]
            self.save_config()

    def toggle_topmost(self):
        self.config['stay_on_top'] = not self.config.get('stay_on_top', True)
        self.root.attributes('-topmost', self.config['stay_on_top'])
        self.save_config()

    def hide_pet(self):
        self.root.withdraw()
        messagebox.showinfo('提示', '桌宠已隐藏，5秒后自动恢复')
        self.root.after(5000, self.show_pet)

    def show_pet(self):
        self.root.deiconify()

    def show_tip(self, message):
        self.destroy_tip()
        w = self.config['window_width']
        self.tip_window = tk.Toplevel(self.root)
        self.tip_window.overrideredirect(True)
        self.tip_window.attributes('-topmost', True)
        self.tip_window.attributes('-transparentcolor', '#010101')
        self.tip_window.configure(bg='#010101')
        pet_x = self.root.winfo_x()
        pet_y = self.root.winfo_y()
        canvas = tk.Canvas(self.tip_window, width=160, height=25, bg='#010101', highlightthickness=0)
        canvas.pack()
        canvas.create_round_rect(2,2,158,23, fill='#667eea', radius=8)
        canvas.create_text(80, 13, text=message, fill='white', font=('微软雅黑', 8))
        self.tip_window.geometry(f"160x25+{pet_x+w//2-80}+{pet_y-30}")

    def destroy_tip(self):
        if hasattr(self, 'tip_window') and self.tip_window:
            try: self.tip_window.destroy()
            except: pass
            self.tip_window = None

    def quit_pet(self):
        if messagebox.askyesno('确认', '确定要退出桌宠吗？'):
            self.save_config()
            self.root.quit()

    def run(self):
        self.root.mainloop()

if __name__ == '__main__':
    pet = DesktopPet()
    pet.run()
