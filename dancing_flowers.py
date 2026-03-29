"""
Flores Dançantes - Feliz Dia das Madrinhas!
Uma animação colorida de flores a dançar e a celebrar.
"""

import tkinter as tk
import math
import random
import wave
import struct
import tempfile
import subprocess
import os
import atexit

# --- Configuration ---
WIDTH = 900
HEIGHT = 700
BG_COLOR = "#1a0a2e"
FPS = 30


# --- Music Generator ---
def generate_melody():
    """Generate a happy melody WAV file and return its path."""
    sample_rate = 44100
    filepath = os.path.join(tempfile.gettempdir(), "madrinhas_melody.wav")

    # Notes (frequency in Hz)
    C4, D4, E4, F4, G4, A4, B4 = 261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88
    C5, D5, E5 = 523.25, 587.33, 659.25

    # Happy melody pattern (note, duration_in_beats)
    melody = [
        (C4, 0.3), (E4, 0.3), (G4, 0.3), (C5, 0.6),
        (B4, 0.3), (G4, 0.3), (E4, 0.3), (G4, 0.6),
        (A4, 0.3), (G4, 0.3), (F4, 0.3), (E4, 0.6),
        (D4, 0.3), (E4, 0.3), (F4, 0.3), (G4, 0.6),
        (E4, 0.3), (G4, 0.3), (A4, 0.3), (C5, 0.6),
        (B4, 0.3), (A4, 0.3), (G4, 0.3), (A4, 0.6),
        (G4, 0.3), (F4, 0.3), (E4, 0.3), (D4, 0.6),
        (C4, 0.3), (E4, 0.3), (G4, 0.3), (C5, 0.9),
        (0, 0.3),  # pause
        (C5, 0.3), (B4, 0.3), (A4, 0.3), (G4, 0.6),
        (A4, 0.3), (B4, 0.3), (C5, 0.3), (D5, 0.6),
        (C5, 0.3), (B4, 0.3), (A4, 0.3), (G4, 0.6),
        (E4, 0.3), (F4, 0.3), (G4, 0.3), (C5, 0.9),
        (0, 0.3),  # pause
    ]

    samples = []
    tempo = 1.0  # seconds per beat
    volume = 0.3

    for freq, duration in melody:
        num_samples = int(sample_rate * duration * tempo)
        for i in range(num_samples):
            t = i / sample_rate
            if freq == 0:
                val = 0
            else:
                # Combine sine waves for a softer sound
                envelope = min(1.0, min(i, num_samples - i) / (sample_rate * 0.05))
                val = (
                    math.sin(2 * math.pi * freq * t) * 0.6 +
                    math.sin(2 * math.pi * freq * 2 * t) * 0.2 +
                    math.sin(2 * math.pi * freq * 0.5 * t) * 0.2
                ) * volume * envelope
            samples.append(int(val * 32767))

    with wave.open(filepath, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f'<{len(samples)}h', *samples))

    return filepath


def play_music_loop(filepath):
    """Play music in a loop using afplay (macOS)."""
    # Use a shell loop so it repeats
    proc = subprocess.Popen(
        f'while true; do afplay "{filepath}"; done',
        shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    # Cleanup on exit
    atexit.register(lambda: proc.kill())
    return proc


# --- Flower class ---
class Flower:
    def __init__(self, canvas, x, y, size, color, petal_color, speed):
        self.canvas = canvas
        self.base_x = x
        self.base_y = y
        self.size = size
        self.color = color
        self.petal_color = petal_color
        self.speed = speed
        self.time = random.uniform(0, math.pi * 2)
        self.parts = []

    def draw(self):
        for part in self.parts:
            self.canvas.delete(part)
        self.parts.clear()

        self.time += self.speed

        sway_x = math.sin(self.time) * 20
        sway_y = math.cos(self.time * 0.7) * 8
        x = self.base_x + sway_x
        y = self.base_y + sway_y

        # Stem
        stem = self.canvas.create_line(
            x, y, x - sway_x * 0.3, y + self.size * 3,
            fill="#2d8a4e", width=3, smooth=True
        )
        self.parts.append(stem)

        # Leaves
        leaf_y = y + self.size * 1.8
        leaf_sway = math.sin(self.time * 1.3) * 5
        for side in [-1, 1]:
            leaf = self.canvas.create_oval(
                x + side * 8 + leaf_sway, leaf_y - 6,
                x + side * 25 + leaf_sway, leaf_y + 6,
                fill="#3aaf5c", outline="#2d8a4e"
            )
            self.parts.append(leaf)

        # Petals
        num_petals = 6
        petal_size = self.size
        bounce = math.sin(self.time * 2) * 3

        for i in range(num_petals):
            angle = (2 * math.pi / num_petals) * i + self.time * 0.5
            px = x + math.cos(angle) * (petal_size + bounce)
            py = y + math.sin(angle) * (petal_size + bounce)
            petal = self.canvas.create_oval(
                px - petal_size * 0.6, py - petal_size * 0.6,
                px + petal_size * 0.6, py + petal_size * 0.6,
                fill=self.petal_color, outline=self.color
            )
            self.parts.append(petal)

        # Center
        center = self.canvas.create_oval(
            x - petal_size * 0.45, y - petal_size * 0.45,
            x + petal_size * 0.45, y + petal_size * 0.45,
            fill=self.color, outline="#fff"
        )
        self.parts.append(center)

        # Smiley face
        eye_size = max(2, petal_size * 0.08)
        left_eye = self.canvas.create_oval(
            x - petal_size * 0.18 - eye_size, y - petal_size * 0.1 - eye_size,
            x - petal_size * 0.18 + eye_size, y - petal_size * 0.1 + eye_size,
            fill="#1a0a2e", outline="#1a0a2e"
        )
        right_eye = self.canvas.create_oval(
            x + petal_size * 0.18 - eye_size, y - petal_size * 0.1 - eye_size,
            x + petal_size * 0.18 + eye_size, y - petal_size * 0.1 + eye_size,
            fill="#1a0a2e", outline="#1a0a2e"
        )
        smile = self.canvas.create_arc(
            x - petal_size * 0.2, y - petal_size * 0.1,
            x + petal_size * 0.2, y + petal_size * 0.2,
            start=200, extent=140, style=tk.ARC, outline="#1a0a2e", width=2
        )
        self.parts.extend([left_eye, right_eye, smile])


# --- Sparkle class ---
class Sparkle:
    def __init__(self, canvas):
        self.canvas = canvas
        self.reset()
        self.part = None

    def reset(self):
        self.x = random.randint(20, WIDTH - 20)
        self.y = random.randint(20, HEIGHT - 150)
        self.life = random.randint(10, 40)
        self.max_life = self.life
        self.size = random.uniform(1, 4)
        self.color = random.choice(["#ffe066", "#ff66b2", "#66ffee", "#ffffff", "#ff9ef7"])

    def draw(self):
        if self.part:
            self.canvas.delete(self.part)
        self.life -= 1
        if self.life <= 0:
            self.reset()

        alpha_ratio = self.life / self.max_life
        current_size = self.size * alpha_ratio
        if current_size < 0.5:
            current_size = 0.5

        self.part = self.canvas.create_oval(
            self.x - current_size, self.y - current_size,
            self.x + current_size, self.y + current_size,
            fill=self.color, outline=""
        )


# --- Heart class ---
class FloatingHeart:
    def __init__(self, canvas):
        self.canvas = canvas
        self.reset()
        self.parts = []

    def reset(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = HEIGHT + 20
        self.speed = random.uniform(0.8, 2.5)
        self.sway_speed = random.uniform(0.02, 0.06)
        self.sway_amount = random.randint(15, 40)
        self.time = random.uniform(0, math.pi * 2)
        self.size = random.randint(8, 16)
        self.color = random.choice(["#ff4d6d", "#ff85a1", "#ff4da6", "#c9184a", "#ff758f"])

    def draw(self):
        for p in self.parts:
            self.canvas.delete(p)
        self.parts.clear()

        self.time += self.sway_speed
        self.y -= self.speed
        y = self.y
        x = self.x + math.sin(self.time) * self.sway_amount

        if self.y < -30:
            self.reset()

        s = self.size
        left = self.canvas.create_oval(x - s, y - s * 0.5, x, y + s * 0.5,
                                        fill=self.color, outline=self.color)
        right = self.canvas.create_oval(x, y - s * 0.5, x + s, y + s * 0.5,
                                         fill=self.color, outline=self.color)
        bottom = self.canvas.create_polygon(
            x - s, y, x + s, y, x, y + s * 1.2,
            fill=self.color, outline=self.color
        )
        self.parts.extend([left, right, bottom])


# --- Main Application ---
class DancingFlowersApp:
    # Thank you messages for the madrinha
    MESSAGES = [
        "Que luz tão bonita que tens... iluminas tudo à tua volta.",
        "Há pessoas que tornam o mundo mais bonito só por existirem.",
        "A tua força inspira e a tua doçura conquista.",
        "Tens a rara magia de fazer tudo parecer mais leve.",
        "Quem te conhece sabe que a bondade tem rosto.",
        "O mundo precisa de mais pessoas com o teu brilho.",
        "Há flores que nascem em jardins, e há tu... que floresces em tudo.",
        "A tua presença é daquelas que aquecem sem precisar de palavras.",
q    ]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Feliz Dia das Madrinhas!")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, bg=BG_COLOR,
                                highlightthickness=0)
        self.canvas.pack()

        # Create grass
        self.canvas.create_rectangle(0, HEIGHT - 80, WIDTH, HEIGHT, fill="#1a5e2a", outline="")
        for i in range(0, WIDTH, 6):
            h = random.randint(10, 35)
            self.canvas.create_line(
                i, HEIGHT - 80, i + random.randint(-4, 4), HEIGHT - 80 - h,
                fill=random.choice(["#2d8a4e", "#3aaf5c", "#228b22"]), width=2
            )

        # Flower data
        petal_colors = ["#ff6b9d", "#c084fc", "#fb923c", "#f472b6", "#a78bfa",
                        "#38bdf8", "#ff6b6b", "#fbbf24", "#34d399"]
        center_colors = ["#fbbf24", "#fb923c", "#f472b6", "#fef08a", "#fde68a"]

        # Create flowers at various positions
        positions = [
            (100, 450, 22), (200, 420, 26), (320, 440, 20), (440, 410, 28),
            (560, 430, 24), (680, 420, 22), (800, 445, 25),
            (150, 480, 18), (370, 490, 16), (600, 485, 19), (750, 475, 17),
        ]

        self.flowers = []
        for x, y, size in positions:
            petal_c = random.choice(petal_colors)
            center_c = random.choice(center_colors)
            speed = random.uniform(0.04, 0.09)
            self.flowers.append(Flower(self.canvas, x, y, size, center_c, petal_c, speed))

        # Create sparkles
        self.sparkles = [Sparkle(self.canvas) for _ in range(45)]

        # Create floating hearts
        self.hearts = [FloatingHeart(self.canvas) for _ in range(10)]

        # Title text with glow effect
        self.title_time = 0
        self.title_parts = []

        # Message rotation
        self.message_index = 0
        self.message_timer = 0

        # Footer
        self.canvas.create_text(
            WIDTH // 2, HEIGHT - 12,
            text="Feito por: Tania Guedes",
            font=("Helvetica", 10),
            fill="#8a7aaa"
        )

        # Start music
        try:
            melody_path = generate_melody()
            self.music_proc = play_music_loop(melody_path)
        except Exception:
            self.music_proc = None

        # Start animation
        self.animate()
        self.root.mainloop()

    def animate(self):
        self.title_time += 0.05
        for p in self.title_parts:
            self.canvas.delete(p)
        self.title_parts.clear()

        # Bouncy title
        title_y = 55 + math.sin(self.title_time * 2) * 8
        scale = 1.0 + math.sin(self.title_time * 3) * 0.03

        # Glow
        glow_colors = ["#ff6b9d", "#c084fc", "#ff85a1"]
        glow_color = glow_colors[int(self.title_time * 2) % len(glow_colors)]

        shadow = self.canvas.create_text(
            WIDTH // 2 + 2, title_y + 2,
            text="Feliz Dia das Madrinhas!",
            font=("Helvetica", int(38 * scale), "bold"),
            fill="#4a0030"
        )
        title = self.canvas.create_text(
            WIDTH // 2, title_y,
            text="Feliz Dia das Madrinhas!",
            font=("Helvetica", int(38 * scale), "bold"),
            fill=glow_color
        )
        self.title_parts.extend([shadow, title])

        # Dancing subtitle letters
        subtitle = "Vamos celebrar!"
        sub_y = 105
        start_x = WIDTH // 2 - len(subtitle) * 7
        rainbow = ["#ff6b6b", "#fbbf24", "#34d399", "#38bdf8", "#a78bfa", "#f472b6"]
        for i, ch in enumerate(subtitle):
            char_y = sub_y + math.sin(self.title_time * 3 + i * 0.4) * 6
            color = rainbow[i % len(rainbow)]
            t = self.canvas.create_text(
                start_x + i * 14, char_y,
                text=ch, font=("Helvetica", 16, "bold"), fill=color
            )
            self.title_parts.append(t)

        # Rotating thank you messages
        self.message_timer += 1
        if self.message_timer >= FPS * 4:  # Change every 4 seconds
            self.message_timer = 0
            self.message_index = (self.message_index + 1) % len(self.MESSAGES)

        msg = self.MESSAGES[self.message_index]
        # Fade effect based on timer
        msg_y = 145
        fade = min(1.0, min(self.message_timer, FPS * 4 - self.message_timer) / (FPS * 0.8))
        fade_colors = ["#4a2060", "#6a3080", "#8a40a0", "#aa50c0", "#c084fc"]
        color_idx = min(int(fade * (len(fade_colors) - 1)), len(fade_colors) - 1)

        msg_shadow = self.canvas.create_text(
            WIDTH // 2 + 1, msg_y + 1,
            text=msg,
            font=("Helvetica", 15, "italic"),
            fill="#2a0040"
        )
        msg_text = self.canvas.create_text(
            WIDTH // 2, msg_y,
            text=msg,
            font=("Helvetica", 15, "italic"),
            fill=fade_colors[color_idx]
        )
        self.title_parts.extend([msg_shadow, msg_text])

        # Decorative line under messages
        line_width = 200 + math.sin(self.title_time * 1.5) * 30
        line = self.canvas.create_line(
            WIDTH // 2 - line_width, 168, WIDTH // 2 + line_width, 168,
            fill="#c084fc", width=1, dash=(4, 4)
        )
        self.title_parts.append(line)

        # Draw all elements
        for sparkle in self.sparkles:
            sparkle.draw()
        for heart in self.hearts:
            heart.draw()
        for flower in self.flowers:
            flower.draw()

        self.root.after(1000 // FPS, self.animate)


# --- Run ---
if __name__ == "__main__":
    DancingFlowersApp()
