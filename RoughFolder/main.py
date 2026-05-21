import tkinter as tk


# -----------------------------
# START FUNCTIONS (THREAD SAFE)
# -----------------------------
def start_pushups():
    subprocess.Popen([sys.executable, "pushupCounter.py"])

def start_squats():
    subprocess.Popen([sys.executable, "SquatCounter.py"])

def start_curls():
    subprocess.Popen([sys.executable, "bicepcurlcounter.py"])


# -----------------------------
# MAIN WINDOW
# -----------------------------
root = tk.Tk()
root.title("AI Fitness Trainer")

# FULLSCREEN MODE
root.attributes('-fullscreen', True)
root.configure(bg="#0f0f0f")


# ESC TO EXIT FULLSCREEN
def exit_fullscreen(event=None):
    root.attributes('-fullscreen', False)


root.bind("<Escape>", exit_fullscreen)


# -----------------------------
# TITLE
# -----------------------------
title = tk.Label(
    root,
    text="🏋 AI FITNESS TRAINER",
    font=("Arial", 30, "bold"),
    fg="white",
    bg="#0f0f0f"
)
title.pack(pady=60)


subtitle = tk.Label(
    root,
    text="Select an exercise to start tracking",
    font=("Arial", 16),
    fg="gray",
    bg="#0f0f0f"
)
subtitle.pack(pady=10)


# -----------------------------
# BUTTON STYLE
# -----------------------------
def create_button(text, command, color):
    return tk.Button(
        root,
        text=text,
        command=command,
        font=("Arial", 18, "bold"),
        width=25,
        height=2,
        bg=color,
        fg="white",
        activebackground="white",
        activeforeground="black",
        bd=0,
        cursor="hand2"
    )


# -----------------------------
# BUTTONS
# -----------------------------
btn1 = create_button("🔥 Push-up Counter", start_pushups, "#ff4d4d")
btn1.pack(pady=20)

btn2 = create_button("🏋 Squat Counter", start_squats, "#4da6ff")
btn2.pack(pady=20)

btn3 = create_button("💪 Bicep Curl Counter", start_curls, "#4dff88")
btn3.pack(pady=20)


# -----------------------------
# EXIT BUTTON
# -----------------------------
exit_btn = tk.Button(
    root,
    text="Exit App",
    command=root.destroy,
    font=("Arial", 14, "bold"),
    width=20,
    bg="gray",
    fg="white",
    cursor="hand2"
)
exit_btn.pack(pady=50)


# -----------------------------
# RUN APP
# -----------------------------
root.mainloop()