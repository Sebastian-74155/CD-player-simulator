import tkinter as tk
from tkinter import filedialog, Listbox, Scrollbar, END, EXTENDED, HORIZONTAL
import pygame
import os
import random
from mutagen.mp3 import MP3
from mutagen.oggvorbis import OggVorbis

class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("CD player simulator")
        self.root.geometry("420x448")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(False, False)

        pygame.mixer.init()

        self.playlist = []
        self.song_names = []
        self.song_durations = []
        self.current_song_index = -1
        self.is_paused = False
        self.shuffle_mode = False
        self.repeat_mode = 0
        self.total_length = 0
        self.playlist_total_time = 0
        self.currently_playing_path = None
        self.current_pos_when_paused = 0

        self.playlist_window = None
        self.song_list = None

        # Scrolling filename
        self.filename_text = tk.StringVar(value="No song selected")
        self.scroll_job = None
        self.scroll_position = 0
        self.full_filename = ""

        # ==================== Display ====================
        display_frame = tk.Frame(root, bg="#f0f0f0")
        display_frame.pack(pady=15, fill=tk.X, padx=20)

        #tk.Label(display_frame, text="Now Playing", font=("Arial", 11, "bold"), bg="#f0f0f0", fg="#333333").pack(anchor="w")

        cd_frame = tk.Frame(display_frame, bg="#1c1c1c", relief="sunken", borderwidth=4)
        cd_frame.pack(fill=tk.X, pady=6)

        inner = tk.Frame(cd_frame, bg="#1c1c1c")
        inner.pack(pady=10, padx=15, fill=tk.X)

        # Track Box
        track_cont = tk.Frame(inner, bg="#1c1c1c")
        track_cont.pack(side=tk.LEFT, padx=(0, 25))
        tk.Label(track_cont, text="TRACK", font=("Arial", 13), bg="#1c1c1c", fg="#17fa02").pack(anchor="w")
        self.track_box = tk.Label(track_cont, text="NO", font=("DSEG7 Classic", 32, "italic"), bg="#1c1c1c", fg="#17fa02", width=3, anchor="e", relief="flat", borderwidth=0, padx=8, pady=5)
        self.track_box.pack()

        # Time Box
        time_cont = tk.Frame(inner, bg="#1c1c1c")
        time_cont.pack(side=tk.RIGHT)
        tk.Label(time_cont, text="TIME", font=("Arial", 13), bg="#1c1c1c", fg="#17fa02").pack(anchor="w")
        self.time_box = tk.Label(time_cont, text="--:--", font=("DSEG7 Classic", 32, "italic"), bg="#1c1c1c", fg="#17fa02", width=9, anchor="e", relief="flat", borderwidth=0, padx=8, pady=5)
        self.time_box.pack()

        # Filename Box
        filename_frame = tk.Frame(root, bg="#1c1c1c", relief="sunken", borderwidth=4)
        filename_frame.pack(fill=tk.X, padx=20, pady=8)
        #tk.Label(filename_frame, text="Now playing", font=("Arial", 9), bg="#1c1c1c", fg="#17fa02").pack(anchor="w")
        self.filename_box = tk.Label(filename_frame, textvariable=self.filename_text, font=("Consolas", 13), bg="#1c1c1c", fg="#17fa02", relief="solid", borderwidth=2, padx=15, pady=8, anchor="w")
        self.filename_box.pack(fill=tk.X)

        # Playback Buttons
        btn_frame = tk.Frame(root, bg="#f0f0f0")
        btn_frame.pack(pady=15)

        # Row 1
        tk.Button(btn_frame, text="PLAY", command=self.play_song, bg="#4CAF50", fg="#ffffff", width=11, relief="raised").grid(row=0, column=0, padx=6, pady=8)
        tk.Button(btn_frame, text="PAUSE", command=self.pause_song, bg="#ebde34", fg="#000000", width=11, relief="raised").grid(row=0, column=1, padx=6, pady=8)
        tk.Button(btn_frame, text="STOP", command=self.stop_song, bg="#f44336", fg="#ffffff", width=11, relief="raised").grid(row=0, column=2, padx=6, pady=8)
        tk.Button(btn_frame, text="OPEN/CLOSE", command=self.toggle_playlist_window, bg="#2196F3", fg="#ffffff", width=11, relief="raised").grid(row=0, column=3, padx=6, pady=8)

        # Row 2
        tk.Button(btn_frame, text="PREV", command=self.prev_song, bg="#e1e1e1", fg="#222222", width=11, relief="raised").grid(row=1, column=0, padx=6, pady=8)
        tk.Button(btn_frame, text="NEXT", command=self.next_song, bg="#e1e1e1", fg="#222222", width=11, relief="raised").grid(row=1, column=1, padx=6, pady=8)

        self.shuffle_btn = tk.Button(btn_frame, text="RAND: OFF", command=self.toggle_shuffle, bg="#e1e1e1", fg="#222222", width=11, relief="raised")
        self.shuffle_btn.grid(row=1, column=2, padx=6, pady=8)

        self.repeat_btn = tk.Button(btn_frame, text="REPT: OFF", command=self.toggle_repeat, bg="#e1e1e1", fg="#222222", width=11, relief="raised")
        self.repeat_btn.grid(row=1, column=3, padx=6, pady=8)

        # Volume
        vol_frame = tk.Frame(root, bg="#f0f0f0")
        vol_frame.pack(fill=tk.X, padx=40, pady=10)
        tk.Label(vol_frame, text="Volume", bg="#f0f0f0", fg="#333333", font=("Arial", 13)).pack(anchor="w")
        self.volume_slider = tk.Scale(vol_frame, from_=0, to=100, orient=HORIZONTAL,
                                      command=self.set_volume, bg="#ffffff", fg="#333333",
                                      troughcolor="#cccccc", length=520)
        self.volume_slider.set(50)
        self.volume_slider.pack(pady=5)
        self.volume_slider.bind("<Button-1>", self.on_volume_click)

        #Playing status
        self.status = tk.Label(root, text="Ready", bg="#b6b6b6", fg="#1c1c1c", font=("Arial", 13), relief="flat", borderwidth=2, padx=20)
        self.status.pack(fill=tk.X)

        self.update_progress()

    # ====================== Pause / Play Logic ======================
    def pause_song(self):
        if not pygame.mixer.music.get_busy():
            return

        if not self.is_paused:
            self.current_pos_when_paused = pygame.mixer.music.get_pos() / 1000
            pygame.mixer.music.pause()
            self.is_paused = True
            self.status.config(text="Paused")
        else:
            pygame.mixer.music.unpause()
            self.is_paused = False
            self.status.config(text="Resumed")

    def play_song(self, index=None):
        if not self.playlist:
            self.status.config(text="Playlist is empty!")
            return

        if index is not None:
            self.current_song_index = index
        elif self.song_list and self.song_list.curselection():
            sel = self.song_list.curselection()[0]
            if sel != self.current_song_index:
                self.current_song_index = sel

        if self.current_song_index == -1:
            self.current_song_index = 0

        song_path = self.playlist[self.current_song_index]
        filename = self.song_names[self.current_song_index]

        if (self.currently_playing_path == song_path and self.is_paused):
            # Resume from paused position
            pygame.mixer.music.unpause()
            self.is_paused = False
            self.status.config(text="Resumed")
        else:
            # Start new song
            pygame.mixer.music.load(song_path)
            pygame.mixer.music.play()
            self.currently_playing_path = song_path
            self.is_paused = False
            self.total_length = self.get_song_length(song_path)
            self.current_pos_when_paused = 0
            self.status.config(text="Playing")

        self.start_filename_scroll(filename)
        total_tracks = len(self.playlist)
        #self.track_box.config(text=f"{self.current_song_index + 1}/{total_tracks}")
        self.track_box.config(text=f"{self.current_song_index + 1}")

    def stop_song(self):
        pygame.mixer.music.stop()
        self.is_paused = False
        self.currently_playing_path = None
        self.current_pos_when_paused = 0
        self.update_display_when_no_song()
        self.stop_filename_scroll()
        self.status.config(text="Stopped")

    # ====================== Progress Update ======================
    def update_progress(self):
        if pygame.mixer.music.get_busy() and not self.is_paused:
            current_pos = pygame.mixer.music.get_pos() / 1000
            self.time_box.config(text=self.format_time(current_pos))

            # Check if song has ended
            if self.total_length > 0 and current_pos >= self.total_length - 0.5:
                if self.repeat_mode == 1:  # Repeat One
                    self.play_song(self.current_song_index)
                elif self.repeat_mode == 2:  # Repeat All
                    self.next_song()
                else:  # Repeat Off → STOP at the end
                    if self.current_song_index == len(self.playlist) - 1:
                        self.stop_song()  # Stop completely after last track
                    else:
                        self.next_song()  # Continue to next if not last

        elif self.is_paused:
            self.time_box.config(text=self.format_time(self.current_pos_when_paused))
        else:
            self.time_box.config(text=self.format_time(self.playlist_total_time))

        self.root.after(200, self.update_progress)

    # ====================== Playlist Window ======================
    def toggle_playlist_window(self):
        if self.playlist_window is None:
            self.create_playlist_window()
        else:
            if self.playlist_window.winfo_viewable():
                self.playlist_window.withdraw()
            else:
                self.playlist_window.deiconify()
                self.refresh_playlist_list()

    def create_playlist_window(self):
        self.playlist_window = tk.Toplevel(self.root)
        self.playlist_window.title("Playlist")
        self.playlist_window.geometry("520x480")
        self.playlist_window.configure(bg="#f0f0f0")
        self.playlist_window.resizable(True, True)
        self.playlist_window.protocol("WM_DELETE_WINDOW", lambda: self.playlist_window.withdraw())

        list_frame = tk.Frame(self.playlist_window, bg="#f0f0f0")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.song_list = Listbox(list_frame, bg="#ffffff", fg="#222222", selectbackground="#0066cc",
                                 selectforeground="#ffffff", font=("Arial", 10), selectmode=EXTENDED,
                                 yscrollcommand=scrollbar.set, relief="solid", borderwidth=1)
        self.song_list.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.song_list.yview)

        self.song_list.bind("<Double-Button-1>", lambda e: self.play_selected())

        ctrl_frame = tk.Frame(self.playlist_window, bg="#f0f0f0")
        ctrl_frame.pack(pady=8)

        for text, cmd, col in [("Open", self.open_files, 0), ("Remove", self.remove_selected, 1),
                               ("Crop", self.crop_selected, 2), ("Clear", self.clear_playlist, 3)]:
            tk.Button(ctrl_frame, text=text, command=cmd,
                      bg="#e1e1e1", fg="#222222", width=10, relief="raised").grid(row=0, column=col, padx=4)

        tk.Button(ctrl_frame, text="↑ Move Up", command=self.move_up,
                  bg="#e1e1e1", fg="#222222", width=10, relief="raised").grid(row=1, column=0, padx=4, pady=6)
        tk.Button(ctrl_frame, text="↓ Move Down", command=self.move_down,
                  bg="#e1e1e1", fg="#222222", width=10, relief="raised").grid(row=1, column=1, padx=4, pady=6)

        self.refresh_playlist_list()

    def refresh_playlist_list(self):
        if not self.song_list:
            return
        self.song_list.delete(0, END)
        for i, (name, duration) in enumerate(zip(self.song_names, self.song_durations), 1):
            entry = f"{i:2d}. {name} [{duration}]"
            self.song_list.insert(END, entry)

    # ====================== File Adding with Duration ======================
    def get_duration_str(self, filepath):
        try:
            if filepath.lower().endswith('.mp3'):
                length = MP3(filepath).info.length
            elif filepath.lower().endswith('.ogg'):
                length = OggVorbis(filepath).info.length
            else:
                length = pygame.mixer.Sound(filepath).get_length()
            minutes = int(length // 60)
            seconds = int(length % 60)
            return f"{minutes:02d}:{seconds:02d}"
        except:
            return "00:00"

    # ====================== Filename Scrolling ======================
    def start_filename_scroll(self, full_name):
        self.full_filename = full_name
        self.scroll_position = 0
        if self.scroll_job:
            self.root.after_cancel(self.scroll_job)
        self.update_scrolling_filename()

    def update_scrolling_filename(self):
        if len(self.full_filename) <= 55:
            self.filename_text.set(self.full_filename)
            return
        visible = self.full_filename[self.scroll_position:] + "   " + self.full_filename
        self.filename_text.set(visible[:55])
        self.scroll_position = (self.scroll_position + 1) % (len(self.full_filename) + 3)
        self.scroll_job = self.root.after(180, self.update_scrolling_filename)

    def stop_filename_scroll(self):
        if self.scroll_job:
            self.root.after_cancel(self.scroll_job)
            self.scroll_job = None
        self.filename_text.set("No song selected")

    # ====================== Playlist Management ======================
    def open_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Audio Files", "*.mp3 *.wav *.ogg")])
        for file in files:
            if file not in self.playlist:
                self.playlist.append(file)
                filename = os.path.basename(file)
                self.song_names.append(filename)
                duration_str = self.get_duration_str(file)
                self.song_durations.append(duration_str)

        self.calculate_playlist_total_time()
        self.update_display_when_no_song()
        self.refresh_playlist_list()

    def remove_selected(self):
        if not self.song_list: return
        selected = self.song_list.curselection()
        if not selected: return
        for idx in sorted(selected, reverse=True):
            del self.playlist[idx]
            del self.song_names[idx]
            del self.song_durations[idx]
            self.song_list.delete(idx)

        if self.current_song_index >= len(self.playlist):
            self.current_song_index = len(self.playlist) - 1 if self.playlist else -1

        self.calculate_playlist_total_time()
        self.update_display_when_no_song()
        self.refresh_playlist_list()

    def crop_selected(self):
        if not self.song_list: return
        selected = list(self.song_list.curselection())
        if not selected: return

        self.playlist = [self.playlist[i] for i in selected]
        self.song_names = [self.song_names[i] for i in selected]
        self.song_durations = [self.song_durations[i] for i in selected]

        self.current_song_index = 0 if self.playlist else -1
        self.calculate_playlist_total_time()
        self.update_display_when_no_song()
        self.refresh_playlist_list()

    def clear_playlist(self):
        self.playlist.clear()
        self.song_names.clear()
        self.song_durations.clear()
        self.current_song_index = -1
        self.currently_playing_path = None
        self.current_pos_when_paused = 0
        self.playlist_total_time = 0
        pygame.mixer.music.stop()
        self.update_display_when_no_song()
        self.refresh_playlist_list()
        self.stop_filename_scroll()

    def move_up(self):
        if not self.song_list or not self.song_list.curselection(): return
        idx = self.song_list.curselection()[0]
        if idx == 0: return
        self.playlist[idx], self.playlist[idx - 1] = self.playlist[idx - 1], self.playlist[idx]
        self.song_names[idx], self.song_names[idx - 1] = self.song_names[idx - 1], self.song_names[idx]
        self.song_durations[idx], self.song_durations[idx - 1] = self.song_durations[idx - 1], self.song_durations[idx]
        self.refresh_playlist_list()
        self.song_list.selection_set(idx - 1)
        if self.current_song_index == idx:
            self.current_song_index -= 1

    def move_down(self):
        if not self.song_list or not self.song_list.curselection(): return
        idx = self.song_list.curselection()[0]
        if idx == len(self.playlist) - 1: return
        self.playlist[idx], self.playlist[idx + 1] = self.playlist[idx + 1], self.playlist[idx]
        self.song_names[idx], self.song_names[idx + 1] = self.song_names[idx + 1], self.song_names[idx]
        self.song_durations[idx], self.song_durations[idx + 1] = self.song_durations[idx + 1], self.song_durations[idx]
        self.refresh_playlist_list()
        self.song_list.selection_set(idx + 1)
        if self.current_song_index == idx:
            self.current_song_index += 1

    def play_selected(self):
        if self.song_list and self.song_list.curselection():
            self.current_song_index = self.song_list.curselection()[0]
            self.play_song()

    # ====================== Core Functions ======================
    def calculate_playlist_total_time(self):
        total_sec = 0
        for filepath in self.playlist:
            try:
                if filepath.lower().endswith('.mp3'):
                    total_sec += MP3(filepath).info.length
                elif filepath.lower().endswith('.ogg'):
                    total_sec += OggVorbis(filepath).info.length
                else:
                    total_sec += pygame.mixer.Sound(filepath).get_length()
            except:
                pass
        self.playlist_total_time = total_sec

    def format_time(self, seconds):
        if seconds <= 0 or seconds >= 6000: return "--:--"
        return f"{int(seconds//60):01d}:{int(seconds%60):02d}"

    def update_display_when_no_song(self):
        total = len(self.playlist)
        if total > 0:
            #self.track_box.config(text=f"{total:02d}/{total:02d}")
            self.track_box.config(text=f"{total}")
            self.time_box.config(text=self.format_time(self.playlist_total_time))
        else:
            self.track_box.config(text="NO")
            self.time_box.config(text="--:--")

    def get_song_length(self, filepath):
        try:
            if filepath.lower().endswith('.mp3'):
                return MP3(filepath).info.length
            elif filepath.lower().endswith('.ogg'):
                return OggVorbis(filepath).info.length
            else:
                return pygame.mixer.Sound(filepath).get_length()
        except:
            return 0

    def next_song(self):
        if not self.playlist: return
        if self.shuffle_mode:
            next_index = random.randint(0, len(self.playlist)-1)
            while next_index == self.current_song_index and len(self.playlist) > 1:
                next_index = random.randint(0, len(self.playlist)-1)
        else:
            next_index = (self.current_song_index + 1) % len(self.playlist)
        self.current_song_index = next_index
        self.play_song()

    def prev_song(self):
        if not self.playlist: return
        prev_index = (self.current_song_index - 1) % len(self.playlist)
        self.current_song_index = prev_index
        self.play_song()

    def toggle_shuffle(self):
        self.shuffle_mode = not self.shuffle_mode
        self.shuffle_btn.config(text=f"RAND: {'ON' if self.shuffle_mode else 'OFF'}",
                                bg="#4CAF50" if self.shuffle_mode else "#17fa02")

    def toggle_repeat(self):
        self.repeat_mode = (self.repeat_mode + 1) % 3
        modes = ["OFF", "ONE", "ALL"]
        self.repeat_btn.config(text=f"REPT: {modes[self.repeat_mode]}")

    def set_volume(self, val):
        pygame.mixer.music.set_volume(int(val) / 100)

    def on_volume_click(self, event):
        width = self.volume_slider.winfo_width()
        if width > 0:
            new_value = max(0, min(100, int((event.x / width) * 100)))
            self.volume_slider.set(new_value)
            self.set_volume(new_value)


if __name__ == "__main__":
    root = tk.Tk()
    player = MusicPlayer(root)
    root.mainloop()