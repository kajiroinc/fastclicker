import customtkinter as ctk
from pynput import mouse, keyboard
import threading
import time

# UI ayarı
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# Mouse controller
mouse_controller = mouse.Controller()

# Global ayarlar
clicking_keys = set()
listener_thread = None
listener = None
running = False
cps = 15
left_key = 'r'
right_key = 'g'

# Thread kontrolü
click_threads = {}
click_thread_flags = {}

# Click loop (sol/sağ)
def click_loop(button_name):
    while click_thread_flags.get(button_name, False):
        if button_name == "left":
            mouse_controller.click(mouse.Button.left)
        elif button_name == "right":
            mouse_controller.click(mouse.Button.right)
        time.sleep(1 / cps)
        
def limit_to_one_char(P):
    return len(P) <= 1

# Tuşa basıldığında
def on_press(key):
    global clicking_keys
    try:
        char = key.char.lower()
        if char == left_key and "left" not in clicking_keys:
            clicking_keys.add("left")
            click_thread_flags["left"] = True
            thread = threading.Thread(target=click_loop, args=("left",), daemon=True)
            click_threads["left"] = thread
            thread.start()
        elif char == right_key and "right" not in clicking_keys:
            clicking_keys.add("right")
            click_thread_flags["right"] = True
            thread = threading.Thread(target=click_loop, args=("right",), daemon=True)
            click_threads["right"] = thread
            thread.start()
    except AttributeError:
        pass

# Tuş bırakıldığında
def on_release(key):
    global clicking_keys
    try:
        char = key.char.lower()
        if char == left_key and "left" in clicking_keys:
            click_thread_flags["left"] = False
            clicking_keys.remove("left")
        elif char == right_key and "right" in clicking_keys:
            click_thread_flags["right"] = False
            clicking_keys.remove("right")
    except AttributeError:
        pass

# Listener başlat
def start_listener():
    global listener, listener_thread, running
    if not running:
        listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        listener.start()
        running = True
        start_button.configure(text="Stop", fg_color="red")
    else:
        stop_listener()

# Listener durdur
def stop_listener():
    global listener, running, clicking_keys, click_thread_flags
    if listener:
        listener.stop()
        listener = None
    clicking_keys.clear()
    click_thread_flags["left"] = False
    click_thread_flags["right"] = False
    running = False
    start_button.configure(text="Start", fg_color="green")

# Ayarları güncelle
def update_settings():
    global cps, left_key, right_key
    try:
        cps_val = float(cps_entry.get())
        left_key_val = left_key_entry.get().lower()
        right_key_val = right_key_entry.get().lower()
        cps = cps_val
        left_key = left_key_val
        right_key = right_key_val
        cps_label.configure(text=f"CPS: {cps}")
    except:
        cps_label.configure(text="Geçersiz değer!")

# GUI
app = ctk.CTk()
app.title("FastClicker GUI")
app.geometry("400x300")

vcmd = app.register(limit_to_one_char)

ctk.CTkLabel(app, text="🔥 FastClicker GUI", font=("Arial", 20)).pack(pady=10)

cps_label = ctk.CTkLabel(app, text=f"CPS: {cps}")
cps_label.pack(pady=5)

cps_entry = ctk.CTkEntry(app, placeholder_text="CPS (örn: 15)")
cps_entry.pack(pady=5)


left_key_entry = ctk.CTkEntry(app, placeholder_text="Sol Tık Tuşu (örn: r)", 
                              validate="key", validatecommand=(vcmd, "%P"))
left_key_entry.pack(pady=5)

right_key_entry = ctk.CTkEntry(app, placeholder_text="Sağ Tık Tuşu (örn: g)", 
                               validate="key", validatecommand=(vcmd, "%P"))
right_key_entry.pack(pady=5)

update_button = ctk.CTkButton(app, text="Ayarları Güncelle", command=update_settings)
update_button.pack(pady=10)

start_button = ctk.CTkButton(app, text="Start", command=start_listener)
start_button.pack(pady=10)

ctk.CTkLabel(app, text="Tuşlara basılı tutarak spam yap.\nStop'a basınca her şey durur.").pack(pady=10)

app.mainloop()


