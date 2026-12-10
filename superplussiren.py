import collections
import json
import math
import os
import shutil
import struct
import subprocess
import threading
import wave
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

SAMPLE_RATE = 44100
CONFIG_DIR = os.path.expanduser("~/.config/super-plus-siren")
PROFILES_FILE = os.path.join(CONFIG_DIR, "profiller.json")

DEFAULT_PROFILES = [
    {
        "name": "Federal Signal Q2B Mekanik Siren",
        "mode": "wail",
        "waveform": "sawtooth",
        "freq_min": 180.0,
        "freq_max": 980.0,
        "rate": 0.14,
        "volume": 0.90,
        "echo_type": "kanyon",
        "echo_delay": 0.28,
        "echo_decay": 0.48,
        "echo_repeats": 4,
    },
    {
        "name": "Federal Signal SmartSiren - Wail",
        "mode": "wail",
        "waveform": "sine",
        "freq_min": 580.0,
        "freq_max": 1480.0,
        "rate": 0.22,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.16,
        "echo_decay": 0.35,
        "echo_repeats": 3,
    },
    {
        "name": "Federal Signal SmartSiren - Yelp",
        "mode": "yelp",
        "waveform": "sine",
        "freq_min": 620.0,
        "freq_max": 1520.0,
        "rate": 3.40,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.14,
        "echo_decay": 0.30,
        "echo_repeats": 2,
    },
    {
        "name": "Federal Signal SmartSiren - Piercer (Priority)",
        "mode": "piercer",
        "waveform": "square",
        "freq_min": 750.0,
        "freq_max": 1650.0,
        "rate": 8.50,
        "volume": 0.85,
        "echo_type": "kapali",
        "echo_delay": 0.10,
        "echo_decay": 0.25,
        "echo_repeats": 1,
    },
    {
        "name": "Federal Signal SmartSiren - Hi-Lo",
        "mode": "hilo",
        "waveform": "square",
        "freq_min": 550.0,
        "freq_max": 740.0,
        "rate": 1.40,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.15,
        "echo_decay": 0.32,
        "echo_repeats": 2,
    },
    {
        "name": "Federal Signal Thunderbolt 1000T (Sivil Savunma)",
        "mode": "wail",
        "waveform": "sawtooth",
        "freq_min": 210.0,
        "freq_max": 640.0,
        "rate": 0.08,
        "volume": 0.92,
        "echo_type": "vadi",
        "echo_delay": 0.42,
        "echo_decay": 0.55,
        "echo_repeats": 5,
    },
    {
        "name": "Federal Signal Thunderbolt 1003 (Çift Ton İkaz)",
        "mode": "dual_hilo",
        "waveform": "sawtooth",
        "freq_min": 420.0,
        "freq_max": 540.0,
        "rate": 0.65,
        "volume": 0.90,
        "echo_type": "vadi",
        "echo_delay": 0.40,
        "echo_decay": 0.52,
        "echo_repeats": 5,
    },
    {
        "name": "Federal Signal 2001-130 Döner Sivil Savunma Sireni",
        "mode": "wail",
        "waveform": "sine",
        "freq_min": 240.0,
        "freq_max": 790.0,
        "rate": 0.07,
        "volume": 0.92,
        "echo_type": "vadi",
        "echo_delay": 0.45,
        "echo_decay": 0.55,
        "echo_repeats": 5,
    },
    {
        "name": "Federal Signal STH-10 Dikine Sivil Savunma Sireni",
        "mode": "rise_hold",
        "waveform": "triangle",
        "freq_min": 260.0,
        "freq_max": 720.0,
        "rate": 0.10,
        "volume": 0.90,
        "echo_type": "kanyon",
        "echo_delay": 0.35,
        "echo_decay": 0.50,
        "echo_repeats": 4,
    },
    {
        "name": "Federal Signal Modulator Elektronik Afet Sireni",
        "mode": "wail",
        "waveform": "triangle",
        "freq_min": 380.0,
        "freq_max": 860.0,
        "rate": 0.12,
        "volume": 0.88,
        "echo_type": "sehir",
        "echo_delay": 0.24,
        "echo_decay": 0.42,
        "echo_repeats": 3,
    },
    {
        "name": "Federal Signal PA300 - Wail",
        "mode": "wail",
        "waveform": "sine",
        "freq_min": 600.0,
        "freq_max": 1450.0,
        "rate": 0.20,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.16,
        "echo_decay": 0.35,
        "echo_repeats": 3,
    },
    {
        "name": "Federal Signal PA300 - Yelp",
        "mode": "yelp",
        "waveform": "sine",
        "freq_min": 640.0,
        "freq_max": 1500.0,
        "rate": 3.20,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.14,
        "echo_decay": 0.30,
        "echo_repeats": 2,
    },
    {
        "name": "Federal Signal Air Horn (Havalı Korna)",
        "mode": "horn",
        "waveform": "sawtooth",
        "freq_min": 310.0,
        "freq_max": 395.0,
        "rate": 12.0,
        "volume": 0.92,
        "echo_type": "sehir",
        "echo_delay": 0.18,
        "echo_decay": 0.38,
        "echo_repeats": 3,
    },
    {
        "name": "Türkiye Emniyet / Polis Sireni (Hızlı İniş Çıkış)",
        "mode": "yelp",
        "waveform": "sine",
        "freq_min": 680.0,
        "freq_max": 1580.0,
        "rate": 2.90,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.15,
        "echo_decay": 0.32,
        "echo_repeats": 2,
    },
    {
        "name": "Türkiye Ambulans / 112 Acil (Hi-Lo)",
        "mode": "hilo",
        "waveform": "sine",
        "freq_min": 520.0,
        "freq_max": 690.0,
        "rate": 1.35,
        "volume": 0.85,
        "echo_type": "sehir",
        "echo_delay": 0.15,
        "echo_decay": 0.30,
        "echo_repeats": 2,
    },
    {
        "name": "İtfaiye Ağır Ton Sireni",
        "mode": "wail",
        "waveform": "sawtooth",
        "freq_min": 340.0,
        "freq_max": 1050.0,
        "rate": 0.18,
        "volume": 0.88,
        "echo_type": "sehir",
        "echo_delay": 0.20,
        "echo_decay": 0.38,
        "echo_repeats": 3,
    },
    {
        "name": "AFAD / Sivil Savunma Genel İkaz Sireni",
        "mode": "wail",
        "waveform": "sine",
        "freq_min": 300.0,
        "freq_max": 820.0,
        "rate": 0.09,
        "volume": 0.90,
        "echo_type": "vadi",
        "echo_delay": 0.40,
        "echo_decay": 0.50,
        "echo_repeats": 4,
    },
    {
        "name": "Endüstriyel Tesis Yangın ve Tahliye Alarmı",
        "mode": "sweep_up",
        "waveform": "square",
        "freq_min": 480.0,
        "freq_max": 1320.0,
        "rate": 1.60,
        "volume": 0.82,
        "echo_type": "salon",
        "echo_delay": 0.12,
        "echo_decay": 0.42,
        "echo_repeats": 4,
    },
    {
        "name": "Gemi ve Liman Sis Düdüğü",
        "mode": "steady",
        "waveform": "sawtooth",
        "freq_min": 145.0,
        "freq_max": 165.0,
        "rate": 0.25,
        "volume": 0.92,
        "echo_type": "vadi",
        "echo_delay": 0.48,
        "echo_decay": 0.55,
        "echo_repeats": 5,
    },
    {
        "name": "Nükleer / Kimyasal Tehlike Kesikli İkazı",
        "mode": "pulse",
        "waveform": "square",
        "freq_min": 880.0,
        "freq_max": 920.0,
        "rate": 2.50,
        "volume": 0.85,
        "echo_type": "salon",
        "echo_delay": 0.14,
        "echo_decay": 0.36,
        "echo_repeats": 3,
    },
]

ECHO_PRESETS = {
    "kapali": ("Yankı Kapalı", 0.0, 0.0, 0),
    "oda": ("Küçük Oda Yankısı", 0.06, 0.28, 2),
    "salon": ("Büyük Salon / Hangar Yankısı", 0.13, 0.42, 4),
    "sehir": ("Şehir İçi Bina Yankısı", 0.18, 0.36, 3),
    "kanyon": ("Kanyon / Dağ Yankısı", 0.30, 0.50, 4),
    "vadi": ("Geniş Vadi / Açık Alan Yankısı", 0.44, 0.56, 5),
}

MODE_OPTIONS = [
    ("wail", "Wail (Yavaş Yükselen ve Alçalan)"),
    ("yelp", "Yelp (Hızlı İniş Çıkış)"),
    ("piercer", "Piercer / Priority (Çok Hızlı Darbe)"),
    ("hilo", "Hi-Lo (Çift Ton Geçişli)"),
    ("dual_hilo", "Dual Hi-Lo (Harmonik Çift Ton)"),
    ("rise_hold", "Yüksel ve Sabit Kal"),
    ("sweep_up", "Sürekli Yukarı Tarama"),
    ("horn", "Air Horn (Modülasyonlu Havalı Korna)"),
    ("pulse", "Kesikli İkaz Darbesi"),
    ("steady", "Sabit Frekanslı İkaz"),
]

WAVEFORM_OPTIONS = [
    ("sine", "Sinüs Dalgası (Yumuşak Elektronik)"),
    ("triangle", "Üçgen Dalgası (Dengeli Orta Ton)"),
    ("sawtooth", "Testere Dişi (Güçlü Mekanik)"),
    ("square", "Kare Dalga (Keskin Endüstriyel)"),
]


class ContinuousEchoProcessor:
    def __init__(self, sample_rate=SAMPLE_RATE, max_delay_sec=2.0):
        self.sample_rate = sample_rate
        self.max_samples = int(sample_rate * max_delay_sec)
        self.buffer = collections.deque([0.0] * self.max_samples, maxlen=self.max_samples)
        self.lp_state = 0.0

    def reset(self):
        self.buffer = collections.deque([0.0] * self.max_samples, maxlen=self.max_samples)
        self.lp_state = 0.0

    def process(self, dry_samples, echo_type, delay_sec, decay, repeats):
        if echo_type == "kapali" or delay_sec <= 0.0 or decay <= 0.0 or repeats <= 0:
            for s in dry_samples:
                self.buffer.append(0.0)
            return dry_samples

        delay_samples = max(1, min(int(self.sample_rate * delay_sec), self.max_samples // 9))
        wet_mix = min(0.85, 0.35 + (repeats * 0.06))
        damping = 0.72
        buf = self.buffer
        lp = self.lp_state
        buf_len = self.max_samples
        out = [0.0] * len(dry_samples)

        for i, dry in enumerate(dry_samples):
            echo_sum = 0.0
            gain = decay
            for rep in range(1, repeats + 1):
                offset = delay_samples * rep
                if offset >= buf_len or gain < 0.008:
                    break
                echo_sum += buf[buf_len - offset] * gain
                gain *= decay

            lp = lp + damping * (echo_sum - lp)
            buf.append(dry + lp * 0.18)

            mixed = dry + (lp * wet_mix)
            if mixed > 0.96:
                mixed = 0.96 + 0.04 * math.tanh((mixed - 0.96) * 5.0)
            elif mixed < -0.96:
                mixed = -0.96 + 0.04 * math.tanh((mixed + 0.96) * 5.0)
            out[i] = mixed

        self.lp_state = lp
        return out


def get_audio_command():
    if shutil.which("pw-cat"):
        return [
            "pw-cat",
            "--playback",
            "--raw",
            "--format=s16",
            f"--rate={SAMPLE_RATE}",
            "--channels=1",
            "-",
        ]
    if shutil.which("paplay"):
        return [
            "paplay",
            "--raw",
            "--format=s16le",
            f"--rate={SAMPLE_RATE}",
            "--channels=1",
        ]
    if shutil.which("aplay"):
        return [
            "aplay",
            "-D",
            "pulse",
            "-q",
            "-t",
            "raw",
            "-f",
            "S16_LE",
            "-r",
            str(SAMPLE_RATE),
            "-c",
            "1",
        ]
    return None


def synthesize_samples(params, duration_sec, phase_start=0.0, time_offset=0.0, echo_proc=None):
    total_samples = max(1, int(SAMPLE_RATE * duration_sec))
    mode = params["mode"]
    waveform = params["waveform"]
    f_min = float(params["freq_min"])
    f_max = float(params["freq_max"])
    rate = max(0.01, float(params["rate"]))
    volume = max(0.0, min(1.0, float(params["volume"])))

    raw = [0.0] * total_samples
    phase = phase_start
    two_pi = 2.0 * math.pi

    for i in range(total_samples):
        t = time_offset + (i / SAMPLE_RATE)
        amp_env = 1.0

        if mode in ("wail", "yelp", "piercer"):
            lfo = 0.5 * (1.0 - math.cos(two_pi * rate * t))
            freq = f_min + (f_max - f_min) * lfo
        elif mode in ("hilo", "dual_hilo"):
            cycle = (t * rate) % 1.0
            freq = f_max if cycle < 0.5 else f_min
        elif mode == "rise_hold":
            ramp = min(1.0, t * rate)
            freq = f_min + (f_max - f_min) * ramp
        elif mode == "sweep_up":
            cycle = (t * rate) % 1.0
            freq = f_min + (f_max - f_min) * cycle
        elif mode == "horn":
            vibrato = 0.5 * (1.0 + math.sin(two_pi * rate * t))
            freq = f_min + (f_max - f_min) * vibrato
        elif mode == "pulse":
            cycle = (t * rate) % 1.0
            amp_env = 1.0 if cycle < 0.55 else 0.0
            freq = f_min + (f_max - f_min) * 0.5
        else:
            freq = f_min

        phase += two_pi * freq / SAMPLE_RATE
        if phase >= two_pi:
            phase %= two_pi

        if waveform == "sine":
            val = math.sin(phase)
        elif waveform == "triangle":
            val = (2.0 / math.pi) * math.asin(math.sin(phase))
        elif waveform == "sawtooth":
            val = (phase / math.pi) - 1.0
        else:
            val = 1.0 if phase < math.pi else -1.0

        if mode == "dual_hilo":
            sub_phase = (phase * 0.75) % two_pi
            val = 0.65 * val + 0.35 * math.sin(sub_phase)

        raw[i] = val * volume * amp_env

    if echo_proc is None:
        echo_proc = ContinuousEchoProcessor()

    processed = echo_proc.process(
        raw,
        params.get("echo_type", "kapali"),
        float(params.get("echo_delay", 0.0)),
        float(params.get("echo_decay", 0.0)),
        int(params.get("echo_repeats", 0)),
    )

    pcm = bytearray(total_samples * 2)
    for i, sample in enumerate(processed):
        clamped = max(-1.0, min(1.0, sample))
        struct.pack_into("<h", pcm, i * 2, int(clamped * 32767.0))

    return bytes(pcm), phase, time_offset + duration_sec


class SirenGeneratorWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Süper Plus Siren")
        self.set_default_size(760, 620)
        self.set_border_width(12)

        self.profiles = self.load_profiles()
        self.is_playing = False
        self.is_exporting = False
        self.play_thread = None
        self.audio_proc = None
        self.quick_handler_id = None

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(main_box)

        header_label = Gtk.Label()
        header_label.set_markup("<b>Süper Plus Siren — Kurumsal Siren ve Akustik Yankı Sentezleyici</b>")
        header_label.set_xalign(0.0)
        main_box.pack_start(header_label, False, False, 0)

        self.notebook = Gtk.Notebook()
        main_box.pack_start(self.notebook, True, True, 0)

        self.build_generator_tab()
        self.build_echo_tab()
        self.build_profiles_tab()
        self.build_export_tab()

        control_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        main_box.pack_start(control_box, False, False, 0)

        self.btn_start = Gtk.Button.new_with_mnemonic("_Sireni Başlat")
        self.btn_start.get_accessible().set_name("Sireni Başlat")
        self.btn_start.connect("clicked", self.on_start_clicked)
        control_box.pack_start(self.btn_start, True, True, 0)

        self.btn_stop = Gtk.Button.new_with_mnemonic("Sireni _Durdur")
        self.btn_stop.get_accessible().set_name("Sireni Durdur")
        self.btn_stop.set_sensitive(False)
        self.btn_stop.connect("clicked", self.on_stop_clicked)
        control_box.pack_start(self.btn_stop, True, True, 0)

        self.status_label = Gtk.Label(label="Durum: Hazır")
        self.status_label.set_xalign(0.0)
        main_box.pack_start(self.status_label, False, False, 0)

        self.apply_profile_to_ui(self.profiles[0])
        self.connect("destroy", self.on_window_destroy)

    def load_profiles(self):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        if os.path.exists(PROFILES_FILE):
            try:
                with open(PROFILES_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    return data
            except Exception:
                pass
        self.save_profiles_to_disk(DEFAULT_PROFILES)
        return [dict(item) for item in DEFAULT_PROFILES]

    def save_profiles_to_disk(self, profiles_list):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(PROFILES_FILE, "w", encoding="utf-8") as f:
            json.dump(profiles_list, f, ensure_ascii=False, indent=2)

    def build_generator_tab(self):
        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        grid.set_border_width(12)

        lbl_quick = Gtk.Label.new_with_mnemonic("Hazır Siren _Profili:")
        lbl_quick.set_xalign(0.0)
        self.combo_quick_profile = Gtk.ComboBoxText()
        self.combo_quick_profile.get_accessible().set_name("Hazır Siren Profili Seçimi")
        lbl_quick.set_mnemonic_widget(self.combo_quick_profile)
        self.quick_handler_id = self.combo_quick_profile.connect("changed", self.on_quick_profile_changed)
        self.refresh_profile_combos()
        grid.attach(lbl_quick, 0, 0, 1, 1)
        grid.attach(self.combo_quick_profile, 1, 0, 1, 1)

        lbl_mode = Gtk.Label.new_with_mnemonic("Siren _Türü:")
        lbl_mode.set_xalign(0.0)
        self.combo_mode = Gtk.ComboBoxText()
        self.combo_mode.get_accessible().set_name("Siren Türü Seçimi")
        lbl_mode.set_mnemonic_widget(self.combo_mode)
        for code, title in MODE_OPTIONS:
            self.combo_mode.append(code, title)
        grid.attach(lbl_mode, 0, 1, 1, 1)
        grid.attach(self.combo_mode, 1, 1, 1, 1)

        lbl_wave = Gtk.Label.new_with_mnemonic("_Dalga Formu:")
        lbl_wave.set_xalign(0.0)
        self.combo_wave = Gtk.ComboBoxText()
        self.combo_wave.get_accessible().set_name("Dalga Formu Seçimi")
        lbl_wave.set_mnemonic_widget(self.combo_wave)
        for code, title in WAVEFORM_OPTIONS:
            self.combo_wave.append(code, title)
        grid.attach(lbl_wave, 0, 2, 1, 1)
        grid.attach(self.combo_wave, 1, 2, 1, 1)

        lbl_fmin = Gtk.Label.new_with_mnemonic("_Alt Frekans (Hz):")
        lbl_fmin.set_xalign(0.0)
        self.spin_fmin = Gtk.SpinButton.new_with_range(50.0, 4000.0, 10.0)
        self.spin_fmin.get_accessible().set_name("Alt Frekans Hertz")
        lbl_fmin.set_mnemonic_widget(self.spin_fmin)
        grid.attach(lbl_fmin, 0, 3, 1, 1)
        grid.attach(self.spin_fmin, 1, 3, 1, 1)

        lbl_fmax = Gtk.Label.new_with_mnemonic("Ü_st Frekans (Hz):")
        lbl_fmax.set_xalign(0.0)
        self.spin_fmax = Gtk.SpinButton.new_with_range(60.0, 5000.0, 10.0)
        self.spin_fmax.get_accessible().set_name("Üst Frekans Hertz")
        lbl_fmax.set_mnemonic_widget(self.spin_fmax)
        grid.attach(lbl_fmax, 0, 4, 1, 1)
        grid.attach(self.spin_fmax, 1, 4, 1, 1)

        lbl_rate = Gtk.Label.new_with_mnemonic("Döngü _Hızı (Hz):")
        lbl_rate.set_xalign(0.0)
        self.spin_rate = Gtk.SpinButton.new_with_range(0.02, 20.0, 0.05)
        self.spin_rate.set_digits(2)
        self.spin_rate.get_accessible().set_name("Döngü Hızı")
        lbl_rate.set_mnemonic_widget(self.spin_rate)
        grid.attach(lbl_rate, 0, 5, 1, 1)
        grid.attach(self.spin_rate, 1, 5, 1, 1)

        lbl_vol = Gtk.Label.new_with_mnemonic("Ses _Seviyesi (%):")
        lbl_vol.set_xalign(0.0)
        self.spin_volume = Gtk.SpinButton.new_with_range(5, 100, 5)
        self.spin_volume.get_accessible().set_name("Ses Seviyesi Yüzde")
        lbl_vol.set_mnemonic_widget(self.spin_volume)
        grid.attach(lbl_vol, 0, 6, 1, 1)
        grid.attach(self.spin_volume, 1, 6, 1, 1)

        self.notebook.append_page(grid, Gtk.Label(label="Siren Ayarları"))

    def build_echo_tab(self):
        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        grid.set_border_width(12)

        lbl_echo_preset = Gtk.Label.new_with_mnemonic("_Yankı Ortamı:")
        lbl_echo_preset.set_xalign(0.0)
        self.combo_echo = Gtk.ComboBoxText()
        self.combo_echo.get_accessible().set_name("Yankı Ortamı Seçimi")
        lbl_echo_preset.set_mnemonic_widget(self.combo_echo)
        for code, (title, _, _, _) in ECHO_PRESETS.items():
            self.combo_echo.append(code, title)
        self.combo_echo.connect("changed", self.on_echo_preset_changed)
        grid.attach(lbl_echo_preset, 0, 0, 1, 1)
        grid.attach(self.combo_echo, 1, 0, 1, 1)

        lbl_delay = Gtk.Label.new_with_mnemonic("Yankı _Gecikmesi (Saniye):")
        lbl_delay.set_xalign(0.0)
        self.spin_echo_delay = Gtk.SpinButton.new_with_range(0.0, 1.50, 0.02)
        self.spin_echo_delay.set_digits(2)
        self.spin_echo_delay.get_accessible().set_name("Yankı Gecikmesi Saniye")
        lbl_delay.set_mnemonic_widget(self.spin_echo_delay)
        grid.attach(lbl_delay, 0, 1, 1, 1)
        grid.attach(self.spin_echo_delay, 1, 1, 1, 1)

        lbl_decay = Gtk.Label.new_with_mnemonic("Yankı _Sönümlenme Oranı:")
        lbl_decay.set_xalign(0.0)
        self.spin_echo_decay = Gtk.SpinButton.new_with_range(0.0, 0.85, 0.05)
        self.spin_echo_decay.set_digits(2)
        self.spin_echo_decay.get_accessible().set_name("Yankı Sönümlenme Oranı")
        lbl_decay.set_mnemonic_widget(self.spin_echo_decay)
        grid.attach(lbl_decay, 0, 2, 1, 1)
        grid.attach(self.spin_echo_decay, 1, 2, 1, 1)

        lbl_repeats = Gtk.Label.new_with_mnemonic("Yankı _Tekrar Sayısı:")
        lbl_repeats.set_xalign(0.0)
        self.spin_echo_repeats = Gtk.SpinButton.new_with_range(0, 8, 1)
        self.spin_echo_repeats.get_accessible().set_name("Yankı Tekrar Sayısı")
        lbl_repeats.set_mnemonic_widget(self.spin_echo_repeats)
        grid.attach(lbl_repeats, 0, 3, 1, 1)
        grid.attach(self.spin_echo_repeats, 1, 3, 1, 1)

        self.notebook.append_page(grid, Gtk.Label(label="Yankı ve Akustik"))

    def build_profiles_tab(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_border_width(12)

        row_select = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl_manage = Gtk.Label.new_with_mnemonic("Kayıtlı _Profiller:")
        self.combo_manage_profile = Gtk.ComboBoxText()
        self.combo_manage_profile.get_accessible().set_name("Kayıtlı Profiller Listesi")
        lbl_manage.set_mnemonic_widget(self.combo_manage_profile)
        row_select.pack_start(lbl_manage, False, False, 0)
        row_select.pack_start(self.combo_manage_profile, True, True, 0)
        box.pack_start(row_select, False, False, 0)

        row_actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btn_load = Gtk.Button.new_with_mnemonic("Seçili Profili _Yükle")
        btn_load.connect("clicked", self.on_load_selected_profile)
        row_actions.pack_start(btn_load, True, True, 0)

        btn_delete = Gtk.Button.new_with_mnemonic("Seçili Profili _Sil")
        btn_delete.connect("clicked", self.on_delete_selected_profile)
        row_actions.pack_start(btn_delete, True, True, 0)

        btn_reset = Gtk.Button.new_with_mnemonic("Varsayılanları _Geri Yükle")
        btn_reset.connect("clicked", self.on_reset_profiles)
        row_actions.pack_start(btn_reset, True, True, 0)
        box.pack_start(row_actions, False, False, 0)

        sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        box.pack_start(sep, False, False, 4)

        row_new = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl_new = Gtk.Label.new_with_mnemonic("Yeni Profil _Adı:")
        self.entry_profile_name = Gtk.Entry()
        self.entry_profile_name.set_placeholder_text("Özel profil adını giriniz")
        self.entry_profile_name.get_accessible().set_name("Yeni Profil Adı")
        lbl_new.set_mnemonic_widget(self.entry_profile_name)
        row_new.pack_start(lbl_new, False, False, 0)
        row_new.pack_start(self.entry_profile_name, True, True, 0)

        btn_save = Gtk.Button.new_with_mnemonic("Mevcut Ayarları Profil Olarak _Kaydet")
        btn_save.connect("clicked", self.on_save_new_profile)
        box.pack_start(row_new, False, False, 0)
        box.pack_start(btn_save, False, False, 0)

        self.refresh_profile_combos()
        self.notebook.append_page(box, Gtk.Label(label="Profil Yönetimi"))

    def build_export_tab(self):
        grid = Gtk.Grid(column_spacing=12, row_spacing=10)
        grid.set_border_width(12)

        lbl_dur = Gtk.Label.new_with_mnemonic("Kayıt _Süresi (Saniye):")
        lbl_dur.set_xalign(0.0)
        self.spin_export_duration = Gtk.SpinButton.new_with_range(1, 36000, 5)
        self.spin_export_duration.set_value(15)
        self.spin_export_duration.get_accessible().set_name("Kayıt Süresi Saniye")
        lbl_dur.set_mnemonic_widget(self.spin_export_duration)
        grid.attach(lbl_dur, 0, 0, 1, 1)
        grid.attach(self.spin_export_duration, 1, 0, 1, 1)

        lbl_fmt = Gtk.Label.new_with_mnemonic("Çıktı _Formatı:")
        lbl_fmt.set_xalign(0.0)
        self.combo_export_format = Gtk.ComboBoxText()
        self.combo_export_format.get_accessible().set_name("Çıktı Dosya Formatı")
        self.combo_export_format.append("wav", "WAV (Kayıpsız PCM Ses Dosyası)")
        self.combo_export_format.append("mp3", "MP3 (Sıkıştırılmış Ses Dosyası)")
        self.combo_export_format.set_active_id("wav")
        lbl_fmt.set_mnemonic_widget(self.combo_export_format)
        grid.attach(lbl_fmt, 0, 1, 1, 1)
        grid.attach(self.combo_export_format, 1, 1, 1, 1)

        self.btn_export = Gtk.Button.new_with_mnemonic("Ses Dosyası Olarak _Dışa Aktar")
        self.btn_export.get_accessible().set_name("Ses Dosyası Olarak Dışa Aktar")
        self.btn_export.connect("clicked", self.on_export_clicked)
        grid.attach(self.btn_export, 0, 2, 2, 1)

        self.notebook.append_page(grid, Gtk.Label(label="Ses Kaydı ve Dışa Aktar"))

    def refresh_profile_combos(self):
        if hasattr(self, "combo_quick_profile"):
            if self.quick_handler_id is not None:
                self.combo_quick_profile.handler_block(self.quick_handler_id)
            self.combo_quick_profile.remove_all()
            for idx, prof in enumerate(self.profiles):
                self.combo_quick_profile.append(str(idx), prof["name"])
            self.combo_quick_profile.set_active(0)
            if self.quick_handler_id is not None:
                self.combo_quick_profile.handler_unblock(self.quick_handler_id)

        if hasattr(self, "combo_manage_profile"):
            self.combo_manage_profile.remove_all()
            for idx, prof in enumerate(self.profiles):
                self.combo_manage_profile.append(str(idx), prof["name"])
            self.combo_manage_profile.set_active(0)

    def get_current_params(self):
        return {
            "mode": self.combo_mode.get_active_id() or "wail",
            "waveform": self.combo_wave.get_active_id() or "sine",
            "freq_min": self.spin_fmin.get_value(),
            "freq_max": self.spin_fmax.get_value(),
            "rate": self.spin_rate.get_value(),
            "volume": self.spin_volume.get_value() / 100.0,
            "echo_type": self.combo_echo.get_active_id() or "kapali",
            "echo_delay": self.spin_echo_delay.get_value(),
            "echo_decay": self.spin_echo_decay.get_value(),
            "echo_repeats": int(self.spin_echo_repeats.get_value()),
        }

    def apply_profile_to_ui(self, profile):
        self.combo_mode.set_active_id(profile.get("mode", "wail"))
        self.combo_wave.set_active_id(profile.get("waveform", "sine"))
        self.spin_fmin.set_value(float(profile.get("freq_min", 400.0)))
        self.spin_fmax.set_value(float(profile.get("freq_max", 1200.0)))
        self.spin_rate.set_value(float(profile.get("rate", 0.25)))
        self.spin_volume.set_value(float(profile.get("volume", 0.85)) * 100.0)

        self.combo_echo.handler_block_by_func(self.on_echo_preset_changed)
        self.combo_echo.set_active_id(profile.get("echo_type", "kapali"))
        self.combo_echo.handler_unblock_by_func(self.on_echo_preset_changed)

        self.spin_echo_delay.set_value(float(profile.get("echo_delay", 0.0)))
        self.spin_echo_decay.set_value(float(profile.get("echo_decay", 0.0)))
        self.spin_echo_repeats.set_value(int(profile.get("echo_repeats", 0)))

    def on_quick_profile_changed(self, combo):
        active_id = combo.get_active_id()
        if active_id is not None:
            idx = int(active_id)
            if 0 <= idx < len(self.profiles):
                self.apply_profile_to_ui(self.profiles[idx])
                self.status_label.set_text(f"Durum: {self.profiles[idx]['name']} yüklendi.")

    def on_echo_preset_changed(self, combo):
        code = combo.get_active_id()
        if code in ECHO_PRESETS:
            _, delay, decay, repeats = ECHO_PRESETS[code]
            self.spin_echo_delay.set_value(delay)
            self.spin_echo_decay.set_value(decay)
            self.spin_echo_repeats.set_value(repeats)

    def on_load_selected_profile(self, _button):
        active_id = self.combo_manage_profile.get_active_id()
        if active_id is not None:
            idx = int(active_id)
            if 0 <= idx < len(self.profiles):
                self.apply_profile_to_ui(self.profiles[idx])
                self.combo_quick_profile.set_active(idx)
                self.status_label.set_text(f"Durum: {self.profiles[idx]['name']} etkinleştirildi.")

    def on_delete_selected_profile(self, _button):
        if len(self.profiles) <= 1:
            self.status_label.set_text("Durum: En az bir profil sistemde kalmalıdır.")
            return
        active_id = self.combo_manage_profile.get_active_id()
        if active_id is not None:
            idx = int(active_id)
            removed = self.profiles.pop(idx)
            self.save_profiles_to_disk(self.profiles)
            self.refresh_profile_combos()
            self.apply_profile_to_ui(self.profiles[0])
            self.status_label.set_text(f"Durum: {removed['name']} silindi.")

    def on_reset_profiles(self, _button):
        self.profiles = [dict(item) for item in DEFAULT_PROFILES]
        self.save_profiles_to_disk(self.profiles)
        self.refresh_profile_combos()
        self.apply_profile_to_ui(self.profiles[0])
        self.status_label.set_text("Durum: Varsayılan tüm profiller geri yüklendi.")

    def on_save_new_profile(self, _button):
        name = self.entry_profile_name.get_text().strip()
        if not name:
            self.status_label.set_text("Durum: Lütfen geçerli bir profil adı giriniz.")
            return
        new_prof = self.get_current_params()
        new_prof["name"] = name
        self.profiles.append(new_prof)
        self.save_profiles_to_disk(self.profiles)
        self.refresh_profile_combos()
        new_idx = len(self.profiles) - 1
        self.combo_quick_profile.set_active(new_idx)
        self.combo_manage_profile.set_active(new_idx)
        self.entry_profile_name.set_text("")
        self.status_label.set_text(f"Durum: {name} profili kaydedildi.")

    def on_start_clicked(self, _button):
        if self.is_playing:
            return
        cmd = get_audio_command()
        if not cmd:
            self.status_label.set_text("Durum: Sistemde uyumlu ses oynatıcısı bulunamadı.")
            return

        self.is_playing = True
        self.btn_start.set_sensitive(False)
        self.btn_stop.set_sensitive(True)
        self.status_label.set_text("Durum: Süper Plus Siren çalınıyor...")

        self.play_thread = threading.Thread(target=self.playback_loop, args=(cmd,), daemon=True)
        self.play_thread.start()

    def playback_loop(self, cmd):
        phase = 0.0
        time_offset = 0.0
        echo_proc = ContinuousEchoProcessor()
        try:
            self.audio_proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            while self.is_playing and self.audio_proc and self.audio_proc.poll() is None:
                params = self.get_current_params()
                pcm, phase, time_offset = synthesize_samples(params, 0.25, phase, time_offset, echo_proc)
                if self.audio_proc and self.audio_proc.stdin:
                    self.audio_proc.stdin.write(pcm)
                    self.audio_proc.stdin.flush()
        except Exception:
            pass
        finally:
            self.stop_audio_process()
            GLib.idle_add(self.on_playback_finished_ui)

    def stop_audio_process(self):
        proc = self.audio_proc
        self.audio_proc = None
        if proc:
            try:
                if proc.stdin:
                    proc.stdin.close()
            except Exception:
                pass
            try:
                proc.terminate()
                proc.wait(timeout=1.0)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def on_playback_finished_ui(self):
        self.is_playing = False
        self.btn_start.set_sensitive(True)
        self.btn_stop.set_sensitive(False)
        self.status_label.set_text("Durum: Siren durduruldu.")
        return False

    def on_stop_clicked(self, _button):
        self.is_playing = False
        self.stop_audio_process()

    def on_export_finished_ui(self, message):
        self.is_exporting = False
        self.btn_export.set_sensitive(True)
        self.status_label.set_text(message)
        return False

    def on_export_clicked(self, _button):
        if self.is_exporting:
            return

        fmt = self.combo_export_format.get_active_id() or "wav"
        duration = float(self.spin_export_duration.get_value())

        if fmt == "mp3" and not shutil.which("ffmpeg"):
            self.status_label.set_text("Durum: MP3 kaydı için sistemde ffmpeg kurulu olmalıdır.")
            return

        dialog = Gtk.FileChooserDialog(
            title="Siren Ses Dosyasını Kaydet",
            parent=self,
            action=Gtk.FileChooserAction.SAVE,
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_SAVE,
            Gtk.ResponseType.ACCEPT,
        )
        dialog.set_do_overwrite_confirmation(True)
        dialog.set_current_name(f"super_plus_siren.{fmt}")

        response = dialog.run()
        filepath = dialog.get_filename()
        dialog.destroy()

        if response != Gtk.ResponseType.ACCEPT or not filepath:
            return

        if not filepath.lower().endswith(f".{fmt}"):
            filepath = f"{filepath}.{fmt}"

        params = self.get_current_params()
        self.is_exporting = True
        self.btn_export.set_sensitive(False)
        self.status_label.set_text("Durum: Ses dosyası oluşturuluyor, lütfen bekleyiniz...")

        def worker():
            chunk_sec = 0.5
            phase = 0.0
            elapsed = 0.0
            echo_proc = ContinuousEchoProcessor()
            try:
                if fmt == "wav":
                    with wave.open(filepath, "wb") as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(SAMPLE_RATE)
                        while elapsed < duration:
                            step = min(chunk_sec, duration - elapsed)
                            pcm, phase, elapsed = synthesize_samples(params, step, phase, elapsed, echo_proc)
                            wf.writeframes(pcm)
                else:
                    cmd = [
                        "ffmpeg",
                        "-y",
                        "-f",
                        "s16le",
                        "-ar",
                        str(SAMPLE_RATE),
                        "-ac",
                        "1",
                        "-i",
                        "pipe:0",
                        "-b:a",
                        "192k",
                        filepath,
                    ]
                    proc = subprocess.Popen(
                        cmd,
                        stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.PIPE,
                    )
                    try:
                        while elapsed < duration:
                            step = min(chunk_sec, duration - elapsed)
                            pcm, phase, elapsed = synthesize_samples(params, step, phase, elapsed, echo_proc)
                            if proc.stdin:
                                proc.stdin.write(pcm)
                        if proc.stdin:
                            proc.stdin.close()
                        _, err_out = proc.communicate()
                        if proc.returncode != 0:
                            err_msg = err_out.decode("utf-8", errors="ignore").strip().splitlines()
                            detail = err_msg[-1] if err_msg else "FFmpeg dönüştürme hatası"
                            raise RuntimeError(detail)
                    except Exception:
                        proc.kill()
                        raise

                GLib.idle_add(self.on_export_finished_ui, f"Durum: Dosya kaydedildi: {filepath}")
            except Exception as err:
                GLib.idle_add(self.on_export_finished_ui, f"Durum: Kayıt hatası oluştu: {err}")

        threading.Thread(target=worker, daemon=True).start()

    def on_window_destroy(self, _widget):
        self.is_playing = False
        self.stop_audio_process()
        Gtk.main_quit()


if __name__ == "__main__":
    win = SirenGeneratorWindow()
    win.show_all()
    Gtk.main()
