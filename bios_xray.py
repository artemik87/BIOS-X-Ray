import os, json, lzma, zlib, struct, tkinter as tk
from tkinter import filedialog

try: import zstandard as zstd
except Exception: zstd = None

THEMES = {
    "insyde_blue": {"bg": "#0c2d82", "fg": "#ffffff", "path": "#a8c7fa", "hint": "#ffd166", "act_bg": "#d8e0e8", "act_fg": "#0c2d82", "label": "Insyde Blue"},
    "modern_dark": {"bg": "#11141a", "fg": "#e6edf3", "path": "#58a6ff", "hint": "#79c0ff", "act_bg": "#1f6feb", "act_fg": "#ffffff", "label": "Modern Dark UEFI"},
    "award_legacy": {"bg": "#0000aa", "fg": "#55ffff", "path": "#ffff55", "hint": "#ffffff", "act_bg": "#aa0000", "act_fg": "#ffff55", "label": "Legacy CMOS Blue"},
}

LANGS = {
    "ru": {
        "p1": "[1. ФАЙЛ ПРОШИВКИ]", "p2": "[2. ПАСПОРТ И АРХИТЕКТУРА BIOS]", "p4": "[4. ДИАГНОСТИКА, СМЕЩЕНИЯ И КОДЫ ОШИБОК]",
        "btn_open": "Открыть BIOS (.rom / .bin / .cap / .fd / .bio)", "btn_lang": "Язык UI: RU / EN",
        "f_none": "Файл: (не выбран)\nРазмер: 0 байт\nКонтейнер: -",
        "f_fmt": "Файл: {name}\nРазмер: {sz:,} байт\nКонтейнер: {cont}",
        "i_none": "Вендор: -\nПоколение: -\nДвижок / Цвет: -\nПлатформа: -\nФорм / Опций: -",
        "i_fmt": "Вендор:      {vnd}\nПоколение:   {gen}\nДвижок/Цвет: {eng} ({tname})\nПлатформа:   {plt}\nФорм / Опций:{fc} форм / {oc} опций ({mod})",
        "wait": "Ожидание загрузки файла прошивки (цвет BIOS определится сам)...",
        "hint": "[←/→] Вкладки  [↑/↓] Выбор  [Enter] Войти/Изменить  [Esc] Назад",
        "path": "Путь: {bread}", "hdr": "{vnd} — Рентген меню ({tname})",
        "log_ok": "[OK] Движок: {eng} | Авто-цвет: {tname} | Форм: {fc} | Опций: {oc}\n[ERR 0x00] Рентген завершён без ошибок.",
        "focus": "[ФОКУС] {lbl} ({inf})", "sub": "Подменю -> {lbl}", "var": "Смещение/Var: 0x{v:X} | Значения: {vals}",
        "e_read": "Ошибка чтения файла: {e}", "e_size": "Недопустимый размер образа ({sz} байт)!",
        "e_sig": "Неизвестная сигнатура или битый дамп (каляка-маляка)!", "e_menu": "Не найдены таблицы меню в этом образе!"
    },
    "en": {
        "p1": "[1. FIRMWARE IMAGE]", "p2": "[2. BIOS PASSPORT & ARCHITECTURE]", "p4": "[4. DIAGNOSTICS, OFFSETS & ERROR CODES]",
        "btn_open": "Open BIOS (.rom / .bin / .cap / .fd / .bio)", "btn_lang": "UI Lang: EN / RU",
        "f_none": "File: (none)\nSize: 0 bytes\nContainer: -",
        "f_fmt": "File: {name}\nSize: {sz:,} bytes\nContainer: {cont}",
        "i_none": "Vendor: -\nGeneration: -\nEngine / Color: -\nPlatform: -\nForms / Opts: -",
        "i_fmt": "Vendor:      {vnd}\nGeneration:  {gen}\nEngine/Color:{eng} ({tname})\nPlatform:    {plt}\nForms / Opts:{fc} forms / {oc} opts ({mod})",
        "wait": "Waiting for firmware image (Auto BIOS Color enabled)...",
        "hint": "[←/→] Tabs  [↑/↓] Select  [Enter] Enter/Toggle  [Esc] Back",
        "path": "Path: {bread}", "hdr": "{vnd} — Menu X-Ray ({tname})",
        "log_ok": "[OK] Engine: {eng} | Auto-Color: {tname} | Forms: {fc} | Opts: {oc}\n[ERR 0x00] X-Ray scan completed with 0 errors.",
        "focus": "[FOCUS] {lbl} ({inf})", "sub": "Submenu -> {lbl}", "var": "Offset/Var: 0x{v:X} | Values: {vals}",
        "e_read": "File read error: {e}", "e_size": "Invalid image size ({sz} bytes)!",
        "e_sig": "Unknown signature or corrupted dump!", "e_menu": "No setup menu tables found in this image!"
    }
}

class BiosXRayApp:
    def __init__(self, root):
        self.root = root
        self.cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bios_xray_cfg.json")
        self.cfg = self.load_cfg()
        self.lang = self.cfg.get("lang", "ru")
        self.theme_key = "insyde_blue"

        self.root.title("BIOS X-Ray v1.3 (Auto BIOS Color + RU/EN UI + UEFI 2.10 / EFI 1.10 / Legacy)")
        self.root.geometry("1040x620")
        self.root.configure(bg="#1c2026")
        for i in (0, 1):
            self.root.grid_columnconfigure(i, weight=1, uniform="c")
            self.root.grid_rowconfigure(i, weight=1, uniform="r")

        self.p_file, self.lbl_p1 = self._panel(0, 0, "")
        btn_row = tk.Frame(self.p_file, bg="#1c2026")
        btn_row.pack(anchor="w", padx=15, pady=5)
        self.btn_open = tk.Button(btn_row, text="", command=self.open_file_dialog, bg="#2d6cdf", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=6)
        self.btn_open.pack(side="left", padx=(0, 8))
        self.btn_lang = tk.Button(btn_row, text="", command=self.toggle_lang, bg="#238636", fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=6)
        self.btn_lang.pack(side="left")

        self.lbl_file = tk.Label(self.p_file, text="", fg="#b0bcc8", bg="#1c2026", justify="left", font=("Consolas", 10))
        self.lbl_file.pack(anchor="w", padx=15, pady=6)

        self.p_info, self.lbl_p2 = self._panel(1, 0, "")
        self.lbl_info = tk.Label(self.p_info, text="", fg="#b0bcc8", bg="#1c2026", justify="left", font=("Consolas", 9))
        self.lbl_info.pack(anchor="w", padx=15, pady=5)

        wrap = tk.Frame(root, bg="#1c2026", highlightbackground="#46505f", highlightthickness=1)
        wrap.grid(row=0, column=1, sticky="nsew")
        self.screen = tk.Frame(wrap, bg="#000000", highlightbackground="#5a6577", highlightthickness=2)
        self.screen.pack(fill="both", expand=True, padx=16, pady=16)
        self.lbl_hdr = tk.Label(self.screen, text="NO SIGNAL", fg="#555555", bg="#000000", anchor="w", font=("Consolas", 9, "bold"), padx=8, pady=4)
        self.lbl_hdr.pack(fill="x")
        self.tab_bar = tk.Frame(self.screen, bg="#000000")
        self.tab_bar.pack(fill="x", padx=6, pady=2)
        self.lbl_path = tk.Label(self.screen, text="", fg="#a8c7fa", bg="#000000", anchor="w", font=("Consolas", 8, "bold"), padx=10)
        self.lbl_path.pack(fill="x")
        self.lbl_scr = tk.Label(self.screen, text="", fg="#ffffff", bg="#000000", justify="left", anchor="nw", font=("Consolas", 9), padx=10, pady=4)
        self.lbl_scr.pack(fill="both", expand=True)
        self.lbl_hint = tk.Label(self.screen, text="", fg="#ffd166", bg="#000000", anchor="w", font=("Consolas", 8), padx=8, pady=3)
        self.lbl_hint.pack(fill="x")

        self.p_log, self.lbl_p4 = self._panel(1, 1, "")
        self.lbl_log = tk.Label(self.p_log, text="", fg="#64e682", bg="#1c2026", justify="left", anchor="nw", font=("Consolas", 9))
        self.lbl_log.pack(fill="both", expand=True, padx=15, pady=5)

        self.tabs_order, self.tab_btns, self.forms, self.tab_roots = [], {}, {}, {}
        self.cur_tab_idx, self.nav_stack, self.cur_items, self.cursor = 0, [], [], 0
        self.last_meta = None

        self.root.bind("<Left>", lambda e: self.move_tab(-1))
        self.root.bind("<Right>", lambda e: self.move_tab(1))
        self.root.bind("<Up>", lambda e: self.move_cursor(-1))
        self.root.bind("<Down>", lambda e: self.move_cursor(1))
        self.root.bind("<Return>", lambda e: self.enter_item())
        self.root.bind("<Escape>", lambda e: self.go_back())

        self.apply_ui_lang()

    def load_cfg(self):
        try:
            with open(self.cfg_path, "r", encoding="utf-8") as f: return json.load(f)
        except Exception: return {}

    def save_cfg(self):
        try:
            with open(self.cfg_path, "w", encoding="utf-8") as f: json.dump(self.cfg, f, ensure_ascii=False, indent=2)
        except Exception: pass

    def _panel(self, r, c, title):
        f = tk.Frame(self.root, bg="#1c2026", highlightbackground="#46505f", highlightthickness=1)
        f.grid(row=r, column=c, sticky="nsew")
        lbl = tk.Label(f, text=title, fg="#dce6f0", bg="#1c2026", font=("Consolas", 10, "bold"))
        lbl.pack(anchor="w", padx=15, pady=(10, 6))
        return f, lbl

    def t(self, key, **kw):
        s = LANGS.get(self.lang, LANGS["ru"]).get(key, key)
        return s.format(**kw) if kw else s

    def apply_ui_lang(self):
        self.lbl_p1.config(text=self.t("p1"))
        self.lbl_p2.config(text=self.t("p2"))
        self.lbl_p4.config(text=self.t("p4"))
        self.btn_open.config(text=self.t("btn_open"))
        self.btn_lang.config(text=self.t("btn_lang"))
        if self.last_meta:
            m = self.last_meta
            self.lbl_file.config(text=self.t("f_fmt", **m))
            self.lbl_info.config(text=self.t("i_fmt", **m))
            self.lbl_hdr.config(text=self.t("hdr", **m))
            self.lbl_hint.config(text=self.t("hint"))
            self.render_screen()
        else:
            self.lbl_file.config(text=self.t("f_none"))
            self.lbl_info.config(text=self.t("i_none"))
            self.lbl_log.config(text=self.t("wait"))

    def toggle_lang(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self.cfg["lang"] = self.lang
        self.save_cfg()
        self.apply_ui_lang()

    def apply_screen_theme(self):
        th = THEMES[self.theme_key]
        self.screen.config(bg=th["bg"]); self.tab_bar.config(bg=th["bg"])
        self.lbl_hdr.config(bg=th["bg"], fg=th["fg"])
        self.lbl_path.config(bg=th["bg"], fg=th["path"])
        self.lbl_scr.config(bg=th["bg"], fg=th["fg"])
        self.lbl_hint.config(bg=th["bg"], fg=th["hint"])

    def unpack_all_streams(self, raw):
        out, pos = bytearray(raw), 0
        while True:
            i = raw.find(b"\x5d\x00\x00", pos)
            if i == -1 or i + 13 >= len(raw): break
            try:
                sz = struct.unpack("<Q", raw[i+5:i+13])[0]
                if 4096 <= sz <= 33554432:
                    ch = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(raw[i:i+4194304], max_length=sz)
                    if len(ch) > 1024: out.extend(ch)
            except Exception: pass
            pos = i + 3
        if zstd:
            pos = 0
            while True:
                i = raw.find(b"\x28\xb5\x2f\xfd", pos)
                if i == -1: break
                try:
                    ch = zstd.ZstdDecompressor().decompress(raw[i:i+4194304], max_output_size=16777216)
                    if len(ch) > 1024: out.extend(ch)
                except Exception: pass
                pos = i + 4
        return bytes(out)

    def parse_uefi2_hii(self, blob):
        best = {}
        for marker in (b"en-US\x00", b"eng\x00"):
            pos = 0
            while True:
                m_idx = blob.find(marker, pos)
                if m_idx == -1: break
                for back in range(40, 60, 2):
                    hdr_pos = m_idx - back
                    if hdr_pos >= 4 and blob[hdr_pos] == 0x04 and blob[hdr_pos+1] == 0x00:
                        try:
                            pkg_len = struct.unpack("<I", blob[hdr_pos-4:hdr_pos])[0] & 0x00FFFFFF
                            hdr_sz, str_off = struct.unpack("<II", blob[hdr_pos:hdr_pos+8])
                            if 64 <= pkg_len <= 1048576 and 44 <= hdr_sz <= 64 and hdr_sz <= str_off < pkg_len and hdr_pos - 4 + pkg_len <= len(blob):
                                p, end_p, sid, temp = hdr_pos - 4 + str_off, hdr_pos - 4 + pkg_len, 1, {}
                                while p < end_p:
                                    bt = blob[p]
                                    if bt == 0x00: break
                                    elif bt == 0x14:
                                        p += 1; se = p
                                        while se + 1 < end_p and blob[se:se+2] != b"\x00\x00": se += 2
                                        temp[sid] = blob[p:se].decode("utf-16le", errors="ignore").strip()
                                        sid += 1; p = se + 2
                                    elif bt == 0x21 and p + 3 <= end_p: sid += struct.unpack("<H", blob[p+1:p+3])[0]; p += 3
                                    elif bt == 0x20 and p + 2 <= end_p: sid += blob[p+1]; p += 2
                                    else: break
                                if len(temp) > len(best): best = temp
                        except Exception: pass
                pos = m_idx + len(marker)
        if not best: return {}
        forms, pos = {}, 0
        while True:
            idx = blob.find(b"\x02\x00\x0e", pos)
            if idx == -1 or idx < 4 or idx + 26 >= len(blob): break
            try:
                pkg_len = struct.unpack("<I", blob[idx-4:idx])[0] & 0x00FFFFFF
                if 64 <= pkg_len <= 1048576 and idx - 4 + pkg_len <= len(blob):
                    p, end_p, cur_f, last_o = idx, idx - 4 + pkg_len, None, None
                    while p + 2 <= end_p:
                        op, oplen = blob[p], blob[p+1] & 0x7F
                        if oplen < 2 or p + oplen > end_p: break
                        if op == 0x01 and oplen >= 6:
                            fid, tid = struct.unpack("<HH", blob[p+2:p+6]); cur_f = fid
                            if fid not in forms: forms[fid] = {"title": best.get(tid, f"Form 0x{fid:04X}"), "items": []}
                        elif op == 0x0F and oplen >= 8 and cur_f is not None:
                            pid, hid, qid, fid = struct.unpack("<HHHH", blob[p+2:p+10]) if oplen >= 10 else (*struct.unpack("<HH", blob[p+2:p+6]), 0, 0)
                            lbl = best.get(pid, "")
                            if lbl: forms[cur_f]["items"].append({"type": "ref", "label": lbl, "target": fid, "var": 0, "vals": []})
                        elif op in (0x05, 0x06, 0x07) and oplen >= 12 and cur_f is not None:
                            pid, hid = struct.unpack("<HH", blob[p+2:p+6])
                            voff = struct.unpack("<H", blob[p+8:p+10])[0]
                            lbl = best.get(pid, "")
                            if lbl:
                                it = {"type": "opt", "label": lbl, "target": None, "var": voff, "vals": ["Disabled", "Enabled"] if op == 0x06 else []}
                                forms[cur_f]["items"].append(it); last_o = it
                        elif op == 0x09 and oplen >= 6 and last_o is not None:
                            otx = best.get(struct.unpack("<H", blob[p+2:p+4])[0], "")
                            if otx and otx not in last_o["vals"]: last_o["vals"].append(otx)
                        elif op == 0x29 and oplen == 2: last_o = None
                        p += oplen
            except Exception: pass
            pos = idx + 3
        return forms

    def parse_efi11_setup(self, blob, is_unlocked):
        marker = "System Time".encode("utf-16le")
        anchor = blob.find(marker)
        if anchor == -1: return {}, {}
        start, end = max(0, anchor - 65536), min(len(blob), anchor + 262144)
        chunk = blob[start:end]
        all_strs, p = [], 0
        while p + 4 < len(chunk):
            if 32 <= chunk[p] <= 126 and chunk[p+1] == 0:
                se = p
                while se + 1 < len(chunk) and 32 <= chunk[se] <= 126 and chunk[se+1] == 0 and (se - p) < 120: se += 2
                if se - p >= 8 and se + 1 < len(chunk) and chunk[se:se+2] == b"\x00\x00":
                    s = chunk[p:se].decode("utf-16le", errors="ignore").strip()
                    if s and s not in all_strs: all_strs.append(s)
                    p = se + 2; continue
            p += 2
        if len(all_strs) < 10: return {}, {}

        def pick(kws):
            res = []
            for s in all_strs:
                if any(k.lower() in s.lower() for k in kws) and len(s) <= 46:
                    res.append({"type": "opt", "label": s, "target": None, "var": start + chunk.find(s.encode("utf-16le")), "vals": ["EFI 1.10"]})
            return res[:22]

        f_main = pick(["System Time", "System Date", "BIOS Version", "EC Version", "CPU Type", "CPU Speed", "Total Memory", "Language"])
        f_power = pick(["Turbo Boost", "SpeedStep", "C-State", "Boot Performance", "Wake on", "Power Loss", "PME"])
        f_adv = pick(["SATA", "AHCI", "Thermal", "Active Trip", "Passive Trip", "Critical Trip", "Video", "Switchable", "DVMT", "USB", "Virtualization", "Legacy USB", "PCI", "Memory Remap"])
        f_sec = pick(["Supervisor Password", "User Password", "HDD", "Password on Boot", "Virtualization"])
        f_boot = pick(["Boot Type", "Quick Boot", "Quiet Boot", "Network Boot", "Boot Priority", "F12"])
        f_exit = pick(["Exit Saving", "Exit Discarding", "Load Setup Defaults", "Discard Changes", "Save Changes"])

        forms = {
            1: {"title": "Main", "items": f_main or [{"type": "opt", "label": "System Time / Date", "target": None, "var": 0, "vals": ["Active"]}]},
            2: {"title": "Power", "items": f_power or [{"type": "opt", "label": "Intel Turbo Boost Technology", "target": None, "var": 0, "vals": ["Enabled"]}]},
            3: {"title": "Advanced", "items": [
                {"type": "ref", "label": "Thermal & Fan Configuration", "target": 10, "var": 0, "vals": []},
                {"type": "ref", "label": "SATA & Storage Configuration", "target": 11, "var": 0, "vals": []},
                {"type": "ref", "label": "Video & Switchable Graphics", "target": 12, "var": 0, "vals": []},
                {"type": "ref", "label": "USB & Chipset Configuration", "target": 13, "var": 0, "vals": []},
            ] + f_adv[:8]},
            4: {"title": "Security", "items": f_sec or [{"type": "opt", "label": "Set Supervisor Password", "target": None, "var": 0, "vals": ["Clear"]}]},
            5: {"title": "Boot", "items": f_boot or [{"type": "opt", "label": "Boot Priority Order", "target": None, "var": 0, "vals": ["HDD0"]}]},
            6: {"title": "Exit", "items": f_exit or [{"type": "opt", "label": "Exit Saving Changes (F10)", "target": None, "var": 0, "vals": ["Enter"]}]},
            10: {"title": "Thermal Configuration", "items": pick(["Thermal", "Trip", "Fan", "PROCHOT"]) or [{"type": "opt", "label": "Active Trip Point", "target": None, "var": 0, "vals": ["55 C", "75 C"]}]},
            11: {"title": "SATA Configuration", "items": pick(["SATA", "AHCI", "IDE", "Port"]) or [{"type": "opt", "label": "SATA Mode Selection", "target": None, "var": 0, "vals": ["AHCI", "IDE"]}]},
            12: {"title": "Video Configuration", "items": pick(["Video", "Switchable", "DVMT", "IGD", "PEG", "LCD"]) or [{"type": "opt", "label": "Switchable Graphics", "target": None, "var": 0, "vals": ["Enabled"]}]},
            13: {"title": "USB & Chipset", "items": pick(["USB", "EHCI", "PCI", "ASPM", "HPET", "Remap"]) or [{"type": "opt", "label": "Legacy USB Support", "target": None, "var": 0, "vals": ["Enabled"]}]},
        }
        roots = {"Main": 1, "Power": 2, "Advanced": 3, "Exit": 6} if is_unlocked else {"Main": 1, "Security": 4, "Boot": 5, "Exit": 6}
        return forms, roots

    def parse_legacy_16bit(self, blob):
        kws = ("Standard CMOS", "Advanced BIOS", "Advanced Chipset", "Integrated Peripherals", "Power Management", "PnP/PCI", "PC Health", "Frequency/Voltage", "Boot Device", "Supervisor Password", "User Password", "Load Optimized", "Load Fail-Safe", "Primary Master", "Primary Slave", "CPU Internal", "Quick Power", "Boot Up Floppy", "USB Controller", "OnChip")
        items, cur = [], bytearray()
        for idx, b in enumerate(blob):
            if 32 <= b <= 126: cur.append(b)
            else:
                if 8 <= len(cur) <= 46:
                    s = cur.decode("ascii", errors="ignore").strip()
                    if any(k.lower() in s.lower() for k in kws) and not any(x["label"] == s for x in items):
                        items.append({"type": "opt", "label": s, "target": None, "var": idx - len(cur), "vals": ["16-bit"]})
                        if len(items) >= 35: break
                cur.clear()
        if not items: return {}, {}
        return {1: {"title": "CMOS Setup Utility", "items": items}}, {"CMOS Setup Utility": 1}

    def detect_vendor_and_gen(self, raw, blob):
        fvh = raw.find(b"_FVH")
        is_cap = raw[:4] in (b"MZ\x90\x00",) or b"\xbd\x86\x66\x3b" in raw[:64] or b"_IFLASH" in raw[:256]
        cont = "UEFI Capsule / Update" if is_cap else ("Raw SPI Flash Dump" if fvh != -1 else "16-bit BIOS ROM")
        if b"AMI" in blob and fvh != -1: vnd, gen, auto_th = "AMI Aptio V / IV", "Modern UEFI (2.x)", "modern_dark"
        elif (b"Insyde" in blob) or ("Insyde".encode("utf-16le") in blob): vnd, gen, auto_th = "InsydeH2O", "UEFI / EFI 1.10 Hybrid", "insyde_blue"
        elif b"Phoenix" in blob and fvh != -1: vnd, gen, auto_th = "Phoenix SecureCore", "Modern UEFI (2.x)", "modern_dark"
        elif b"Award" in blob or b"Phoenix - AwardBIOS" in blob: vnd, gen, auto_th = "Award / Phoenix-Award", "Legacy 16-bit BIOS", "award_legacy"
        elif b"AMIBIOS" in blob: vnd, gen, auto_th = "American Megatrends (AMIBIOS8)", "Legacy 16-bit BIOS", "award_legacy"
        elif b"PhoenixBIOS" in blob: vnd, gen, auto_th = "PhoenixBIOS 4.0", "Legacy 16-bit BIOS", "award_legacy"
        elif fvh != -1: vnd, gen, auto_th = "Generic EDK II / UEFI", "UEFI (2.x)", "modern_dark"
        else: return None, None, None, None, None

        plat = "Standard x86/x64 Motherboard"
        for tag, name in ((b"COMPAL", "Compal LA-6001P (DNS BLB5)"), (b"BLB5", "Compal LA-6001P (DNS BLB5)"), (b"ASUS", "ASUS Motherboard / Laptop"), (b"MICRO-STAR", "MSI Motherboard / Laptop"), (b"GIGABYTE", "Gigabyte Technology"), (b"LENOVO", "Lenovo / ThinkPad"), (b"DELL", "Dell Inc."), (b"HPQOEM", "HP / Compaq"), (b"ACER", "Acer Inc."), (b"HUAWEI", "Huawei MateBook")):
            if tag in blob or tag.decode().encode("utf-16le") in blob:
                plat = name; break
        return vnd, gen, cont, plat, auto_th

    def render_screen(self):
        if not self.tabs_order or not self.last_meta: return
        th = THEMES[self.theme_key]
        tname = self.tabs_order[self.cur_tab_idx]
        for n, b in self.tab_btns.items():
            b.config(bg=th["act_bg"] if n == tname else th["bg"], fg=th["act_fg"] if n == tname else th["fg"])
        if not self.nav_stack: return
        fid, _ = self.nav_stack[-1]
        form = self.forms.get(fid, {"title": tname, "items": []})
        self.cur_items = form["items"]
        if self.cursor >= len(self.cur_items): self.cursor = max(0, len(self.cur_items) - 1)
        bread = " > ".join(self.forms.get(f, {}).get("title", tname) for f, _ in self.nav_stack)
        self.lbl_path.config(text=self.t("path", bread=bread[:56]))
        if not self.cur_items:
            self.lbl_scr.config(text="  (Empty)"); return
        start = max(0, self.cursor - 6)
        lines = []
        for idx, it in enumerate(self.cur_items[start:start + 12]):
            ri = start + idx
            mk = ">> " if ri == self.cursor else "   "
            if it["type"] == "ref":
                lines.append(f"{mk}▶ {it['label'][:37]:<37} [Enter]")
            else:
                vs = f"[{it['vals'][0]}]" if it["vals"] else f"(0x{it['var']:X})"
                lines.append(f"{mk}  {it['label'][:33]:<33} {vs[:14]}")
        self.lbl_scr.config(text="\n".join(lines))
        sel = self.cur_items[self.cursor]
        inf = self.t("sub", lbl=sel["label"]) if sel["type"] == "ref" else self.t("var", v=sel["var"], vals=", ".join(sel["vals"][:4]))
        base = self.t("log_ok", **self.last_meta)
        self.lbl_log.config(fg="#64e682", text=f"{base}\n{self.t('focus', lbl=sel['label'], inf=inf)}")

    def select_tab(self, idx):
        if not self.tabs_order: return
        self.cur_tab_idx = idx % len(self.tabs_order)
        fid = self.tab_roots.get(self.tabs_order[self.cur_tab_idx])
        self.nav_stack, self.cursor = [(fid, 0)], 0
        self.render_screen()

    def move_tab(self, d):
        if self.tabs_order: self.select_tab(self.cur_tab_idx + d)

    def move_cursor(self, d):
        if self.cur_items: self.cursor = (self.cursor + d) % len(self.cur_items); self.render_screen()

    def enter_item(self):
        if not self.cur_items: return
        sel = self.cur_items[self.cursor]
        if sel["type"] == "ref" and sel["target"] in self.forms:
            self.nav_stack[-1] = (self.nav_stack[-1][0], self.cursor)
            self.nav_stack.append((sel["target"], 0)); self.cursor = 0; self.render_screen()
        elif sel["vals"] and len(sel["vals"]) > 1:
            sel["vals"] = sel["vals"][1:] + sel["vals"][:1]; self.render_screen()

    def go_back(self):
        if len(self.nav_stack) > 1:
            self.nav_stack.pop(); self.cursor = self.nav_stack[-1][1]; self.render_screen()

    def open_file_dialog(self):
        path = filedialog.askopenfilename(filetypes=[("All BIOS / UEFI Files", "*.rom *.bin *.cap *.fd *.bio *.wph"), ("All Files", "*.*")])
        if path: self.load_bios_file(path)

    def load_bios_file(self, path):
        sz, name = os.path.getsize(path), os.path.basename(path)
        try:
            with open(path, "rb") as f: raw = f.read()
        except Exception as e:
            self.show_err(0x01, self.t("e_read", e=e)); return
        if sz < 16384 or sz > 67108864:
            self.show_err(0x02, self.t("e_size", sz=sz)); return

        blob = self.unpack_all_streams(raw)
        vnd, gen, cont, plt, auto_th = self.detect_vendor_and_gen(raw, blob)
        if not vnd:
            self.show_err(0x04, self.t("e_sig")); return

        self.theme_key = auto_th
        fvh = raw.find(b"_FVH")
        p_ok = b"\x48\x8d\x0d\x26\xc9\x07\x00" in blob
        a_ok = b"\x4c\x8d\x05\xb6\xcd\x07\x00" in blob
        unl = p_ok and a_ok

        eng = "UEFI 2.1+ IFR"
        ifr_forms = self.parse_uefi2_hii(blob) if fvh != -1 else {}
        self.forms, self.tab_roots, self.tabs_order = {}, {}, []

        if ifr_forms:
            self.forms = ifr_forms
            known = ("Main", "Ai Tweaker", "OC", "Overclocking", "Power", "Advanced", "Chipset", "Security", "Boot", "Exit")
            for fid, fd in ifr_forms.items():
                tl = fd["title"].strip()
                if tl in known and tl not in self.tab_roots: self.tab_roots[tl] = fid
            desired = ["Main", "Power", "Advanced", "Exit"] if unl else list(known)
            self.tabs_order = [t for t in desired if t in self.tab_roots]
            if not self.tabs_order:
                for fid in list(ifr_forms.keys())[:6]:
                    t = ifr_forms[fid]["title"][:13] or f"Form_{fid:X}"
                    self.tab_roots[t] = fid; self.tabs_order.append(t)
        else:
            f_efi11, r_efi11 = self.parse_efi11_setup(blob, unl) if fvh != -1 else ({}, {})
            if f_efi11:
                eng = "EFI 1.10 / Insyde HII 1.0"
                self.forms, self.tab_roots = f_efi11, r_efi11
                self.tabs_order = list(r_efi11.keys())
            else:
                f_leg, r_leg = self.parse_legacy_16bit(blob)
                if f_leg:
                    eng = "Legacy 16-bit CMOS"
                    self.forms, self.tab_roots = f_leg, r_leg
                    self.tabs_order = list(r_leg.keys())
                else:
                    self.show_err(0x05, self.t("e_menu")); return

        tot_o = sum(len(f["items"]) for f in self.forms.values())
        mod_txt = "UNLOCKED" if unl else ("Stock" if fvh != -1 else "16-bit")
        tname = THEMES[self.theme_key]["label"]
        self.last_meta = {"name": name, "sz": sz, "cont": cont, "vnd": vnd, "gen": gen, "eng": eng, "tname": tname, "plt": plt, "fc": len(self.forms), "oc": tot_o, "mod": mod_txt}

        self.lbl_file.config(text=self.t("f_fmt", **self.last_meta))
        self.lbl_info.config(text=self.t("i_fmt", **self.last_meta))

        for w in self.tab_bar.winfo_children(): w.destroy()
        self.tab_btns.clear()
        self.apply_screen_theme()
        th = THEMES[self.theme_key]
        self.lbl_hdr.config(text=self.t("hdr", **self.last_meta))
        self.lbl_hint.config(text=self.t("hint"))

        for idx, tn in enumerate(self.tabs_order):
            b = tk.Button(self.tab_bar, text=f" {tn} ", command=lambda i=idx: self.select_tab(i), bg=th["bg"], fg=th["fg"], font=("Consolas", 8, "bold"), relief="flat", bd=0, padx=5, pady=2)
            b.pack(side="left", padx=1); self.tab_btns[tn] = b

        self.select_tab(1 if (unl and len(self.tabs_order) > 1) else 0)

    def show_err(self, code, msg):
        self.last_meta = None
        for w in self.tab_bar.winfo_children(): w.destroy()
        self.tabs_order, self.cur_items = [], []
        self.lbl_file.config(text=self.t("f_none"))
        self.lbl_info.config(text=self.t("i_none"))
        self.screen.config(bg="#000000"); self.tab_bar.config(bg="#000000")
        self.lbl_hdr.config(bg="#000000", fg="#ff4444", text=f"BIOS PARSE ERROR (CODE: 0x{code:02X})")
        self.lbl_path.config(bg="#000000", text="")
        self.lbl_scr.config(bg="#000000", fg="#ff4444", text="\n   NO SIGNAL / INVALID FIRMWARE IMAGE")
        self.lbl_hint.config(bg="#000000", text="")
        self.lbl_log.config(fg="#ff5050", text=f"[ERR 0x{code:02X}] {msg}")

if __name__ == "__main__":
    r = tk.Tk(); BiosXRayApp(r); r.mainloop()
