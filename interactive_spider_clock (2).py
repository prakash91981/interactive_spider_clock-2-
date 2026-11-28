import tkinter as tk
from tkinter import filedialog, messagebox
import math
from datetime import datetime
import inspect
import sys

class InteractiveSpiderClock:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive Spider Clock")
        self.root.geometry("560x620")
        self.root.configure(bg="#ffffff")
        self.root.resizable(False, False)

        self.interactive_mode = False
        self.cx = 280.0
        self.cy = 270.0
        self.target_x = 280.0
        self.target_y = 270.0
        self.current_x = 280.0
        self.current_y = 270.0

        self.canvas = tk.Canvas(
            root, width=560, height=540, bg="#ffffff", highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Motion>", self.on_mouse_move)

        # Control Bar
        controls = tk.Frame(root, bg="#ffffff", pady=12)
        controls.pack(fill="x", side="bottom")

        btn_container = tk.Frame(controls, bg="#ffffff")
        btn_container.pack()

        self.mode_btn = tk.Button(
            btn_container,
            text="Mode: Live Time",
            font=("Segoe UI", 10, "bold"),
            bg="#f3f4f6",
            fg="#111111",
            activebackground="#e5e7eb",
            relief="solid",
            bd=1,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.toggle_mode,
        )
        self.mode_btn.pack(side="left", padx=8)

        self.download_btn = tk.Button(
            btn_container,
            text="Download Python Code",
            font=("Segoe UI", 10, "bold"),
            bg="#111111",
            fg="#ffffff",
            activebackground="#d92b2b",
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.download_code,
        )
        self.download_btn.pack(side="left", padx=8)

        self.animate()

    def toggle_mode(self):
        self.interactive_mode = not self.interactive_mode
        if self.interactive_mode:
            self.mode_btn.config(text="Mode: Follow Cursor")
        else:
            self.mode_btn.config(text="Mode: Live Time")
            self.target_x = self.cx
            self.target_y = self.cy

    def on_mouse_move(self, event):
        if not self.interactive_mode:
            return
        dx = event.x - self.cx
        dy = event.y - self.cy
        dist = math.hypot(dx, dy)
        max_dist = 140.0
        if dist > max_dist:
            self.target_x = self.cx + (dx / dist) * max_dist
            self.target_y = self.cy + (dy / dist) * max_dist
        else:
            self.target_x = float(event.x)
            self.target_y = float(event.y)

    def draw_gear(self, gx, gy, outer_r, inner_r, hole_r, teeth, angle_deg, color):
        points = []
        step = (math.pi * 2) / teeth
        rot = math.radians(angle_deg)

        for i in range(teeth):
            a1 = i * step + rot
            a2 = a1 + step * 0.25
            a3 = a1 + step * 0.50
            a4 = a1 + step * 0.75

            points.extend([
                gx + inner_r * math.cos(a1), gy + inner_r * math.sin(a1),
                gx + outer_r * math.cos(a2), gy + outer_r * math.sin(a2),
                gx + outer_r * math.cos(a3), gy + outer_r * math.sin(a3),
                gx + inner_r * math.cos(a4), gy + inner_r * math.sin(a4),
            ])

        self.canvas.create_polygon(points, outline=color, fill="", width=1.2)
        self.canvas.create_oval(
            gx - hole_r, gy - hole_r, gx + hole_r, gy + hole_r,
            outline=color, width=1.2
        )

        for s in range(6):
            sa = (s * math.pi / 3) + rot
            self.canvas.create_line(
                gx + hole_r * math.cos(sa),
                gy + hole_r * math.sin(sa),
                gx + (inner_r - 4) * math.cos(sa),
                gy + (inner_r - 4) * math.sin(sa),
                fill=color,
                width=1.2,
            )

    def rotate_point(self, px, py, angle_rad, ox, oy):
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        rx = px * cos_a - py * sin_a + ox
        ry = px * sin_a + py * cos_a + oy
        return rx, ry

    def draw_spider(self, sx, sy, angle_deg):
        rad = math.radians(angle_deg)

        # Red Upper/Mid Legs
        red_legs = [
            [(-8, -6), (-26, -24), (-18, -46)],
            [(8, -6), (26, -24), (18, -46)],
            [(-10, 0), (-32, -12), (-36, -30)],
            [(10, 0), (32, -12), (36, -30)],
        ]
        # Black Lower/Rear Legs
        black_legs = [
            [(-10, 5), (-30, 14), (-34, 38)],
            [(10, 5), (30, 14), (34, 38)],
            [(-7, 10), (-22, 32), (-16, 58)],
            [(7, 10), (22, 32), (16, 58)],
        ]

        for leg in red_legs:
            pts = [coord for pt in leg for coord in self.rotate_point(pt[0], pt[1], rad, sx, sy)]
            self.canvas.create_line(
                pts, fill="#e02424", width=2.5, capstyle="round", joinstyle="round"
            )

        for leg in black_legs:
            pts = [coord for pt in leg for coord in self.rotate_point(pt[0], pt[1], rad, sx, sy)]
            self.canvas.create_line(
                pts, fill="#0b0b0b", width=2.5, capstyle="round", joinstyle="round"
            )

        # Abdomen & Cephalothorax
        abdomen_pts = []
        for i in range(20):
            a = (i * 2 * math.pi) / 20
            rx, ry = self.rotate_point(9.5 * math.cos(a), 11 + 13 * math.sin(a), rad, sx, sy)
            abdomen_pts.extend([rx, ry])
        self.canvas.create_polygon(abdomen_pts, fill="#0b0b0b", outline="#0b0b0b")

        head_pts = []
        for i in range(16):
            a = (i * 2 * math.pi) / 16
            rx, ry = self.rotate_point(6.5 * math.cos(a), -6 + 6.5 * math.sin(a), rad, sx, sy)
            head_pts.extend([rx, ry])
        self.canvas.create_polygon(head_pts, fill="#0b0b0b", outline="#0b0b0b")

        # Red Hourglass Accent
        hourglass_local = [(0, 7), (-3, 11), (0, 15), (3, 11)]
        hg_pts = [coord for pt in hourglass_local for coord in self.rotate_point(pt[0], pt[1], rad, sx, sy)]
        self.canvas.create_polygon(hg_pts, fill="#e02424", outline="#e02424")

    def draw_hand(self, sx, sy, angle_deg, length, width):
        rad = math.radians(angle_deg - 90)
        ex = sx + length * math.cos(rad)
        ey = sy + length * math.sin(rad)
        self.canvas.create_line(
            sx, sy, ex, ey, fill="#111111", width=width, capstyle="round"
        )

    def animate(self):
        self.canvas.delete("all")

        now = datetime.now()
        sec = now.second + now.microsecond / 1_000_000.0
        minute = now.minute + sec / 60.0
        hour = (now.hour % 12) + minute / 60.0

        sec_deg = sec * 6.0
        min_deg = minute * 6.0
        hr_deg = hour * 30.0

        self.current_x += (self.target_x - self.current_x) * 0.12
        self.current_y += (self.target_y - self.current_y) * 0.12

        # 1. Hanging Web Thread
        self.canvas.create_line(
            self.cx, 0, self.current_x, self.current_y, fill="#555555", width=1.4
        )

        # 2. Decorative Background Gears
        self.draw_gear(self.cx - 38, self.cy, 60, 51, 23, 18, sec_deg * 0.5, "#f2b8c0")
        self.draw_gear(self.cx + 38, self.cy, 55, 46, 21, 16, -sec_deg * 0.5, "#f5b0ba")
        self.draw_gear(self.cx, self.cy - 38, 45, 37, 16, 14, sec_deg * 0.8, "#f7c6cd")

        # 3. Clock Numbers
        num_radius = 210
        for n in range(1, 13):
            angle = ((n - 3) * 2 * math.pi) / 12
            nx = self.cx + num_radius * math.cos(angle)
            ny = self.cy + num_radius * math.sin(angle)
            self.canvas.create_text(
                nx, ny, text=str(n), font=("Comic Sans MS", 20, "bold"), fill="#333333"
            )

        # 4. Clock Hands
        self.draw_hand(self.current_x, self.current_y, hr_deg, 110, 3.2)
        self.draw_hand(self.current_x, self.current_y, min_deg, 155, 2.2)
        self.draw_hand(self.current_x, self.current_y, sec_deg, 175, 1.4)

        # 5. Central Spider
        wiggle = math.sin(sec * math.pi * 2) * 3.0
        if self.interactive_mode:
            dx = self.target_x - self.current_x
            dy = self.target_y - self.current_y
            spider_angle = math.degrees(math.atan2(dy, dx)) + 90 if math.hypot(dx, dy) > 1 else wiggle
        else:
            spider_angle = wiggle

        self.draw_spider(self.current_x, self.current_y, spider_angle)
        self.root.after(16, self.animate)

    def download_code(self):
        pass

if __name__ == "__main__":
    root = tk.Tk()
    app = InteractiveSpiderClock(root)
    root.mainloop()
