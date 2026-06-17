import tkinter as tk
from tkinter import ttk, messagebox


def trapesium(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    elif a <= x < b:
        return (x - a) / (b - a) if b != a else 1.0
    elif b <= x <= c:
        return 1.0
    elif c < x <= d:
        return (d - x) / (d - c) if d != c else 1.0
    return 0.0


def segitiga(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    elif b < x < c:
        return (c - x) / (c - b)
    return 0.0


def fuzzifikasi(ipk, prestasi, organisasi, kehadiran):
    mu = {}
    mu['ipk_rendah']  = trapesium(ipk, 0, 0, 1.5, 2.5)
    mu['ipk_sedang']  = segitiga(ipk, 2.0, 2.75, 3.5)
    mu['ipk_tinggi']  = trapesium(ipk, 3.0, 3.5, 4.0, 4.0)
    mu['prs_rendah']  = trapesium(prestasi, 0, 0, 20, 40)
    mu['prs_sedang']  = segitiga(prestasi, 30, 50, 70)
    mu['prs_tinggi']  = trapesium(prestasi, 60, 80, 100, 100)
    mu['org_rendah']  = trapesium(organisasi, 0, 0, 20, 40)
    mu['org_sedang']  = segitiga(organisasi, 30, 50, 70)
    mu['org_tinggi']  = trapesium(organisasi, 60, 80, 100, 100)
    mu['had_rendah']  = trapesium(kehadiran, 0, 0, 60, 75)
    mu['had_sedang']  = segitiga(kehadiran, 65, 77.5, 90)
    mu['had_tinggi']  = trapesium(kehadiran, 80, 90, 100, 100)
    return mu


def get_label(ipk_lv, prs_lv, org_lv, had_lv):
    """Tentukan label output berdasarkan kombinasi level input."""
    score = 0
    bobot = {'rendah': 0, 'sedang': 1, 'tinggi': 2}
    score = bobot[ipk_lv]*3 + bobot[prs_lv]*2 + bobot[org_lv]*2 + bobot[had_lv]*1
    # max score = 6+4+4+2 = 16
    if score >= 11:
        return "Sangat Baik"
    elif score >= 6:
        return "Baik"
    else:
        return "Cukup"


def inferensi(mu, x1, x2, x3, x4):
    z = 35*x1 + 25*x2 + 20*x3 + 15*x4 + 5

    ipk_levels = [('rendah', mu['ipk_rendah']), ('sedang', mu['ipk_sedang']), ('tinggi', mu['ipk_tinggi'])]
    prs_levels = [('rendah', mu['prs_rendah']), ('sedang', mu['prs_sedang']), ('tinggi', mu['prs_tinggi'])]
    org_levels = [('rendah', mu['org_rendah']), ('sedang', mu['org_sedang']), ('tinggi', mu['org_tinggi'])]
    had_levels = [('rendah', mu['had_rendah']), ('sedang', mu['had_sedang']), ('tinggi', mu['had_tinggi'])]

    rules = []
    r = 1
    for ipk_lv, mu_ipk in ipk_levels:
        for prs_lv, mu_prs in prs_levels:
            for org_lv, mu_org in org_levels:
                for had_lv, mu_had in had_levels:
                    alpha = min(mu_ipk, mu_prs, mu_org, mu_had)
                    label = get_label(ipk_lv, prs_lv, org_lv, had_lv)
                    rules.append((f"R{r}", alpha, z, label))
                    r += 1

    return rules


def defuzzifikasi(hasil_rules):
    pembilang = sum(alpha * z for _, alpha, z, _ in hasil_rules)
    penyebut  = sum(alpha     for _, alpha, z, _ in hasil_rules)
    return pembilang / penyebut if penyebut != 0 else 0.0


def interpretasi(z_star):
    if z_star <= 45:
        return "Cukup"
    elif z_star <= 75:
        return "Baik"
    else:
        return "Sangat Baik"


def hitung(ipk, prestasi, organisasi, kehadiran):
    x1, x2, x3, x4 = ipk/4, prestasi/100, organisasi/100, kehadiran/100
    mu          = fuzzifikasi(ipk, prestasi, organisasi, kehadiran)
    hasil_rules = inferensi(mu, x1, x2, x3, x4)
    z_star      = defuzzifikasi(hasil_rules)
    label       = interpretasi(z_star)
    return mu, hasil_rules, z_star, label


class AplikasiFuzzy:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Penentuan Mahasiswa Berprestasi")
        self.root.geometry("680x780")
        self.root.resizable(False, False)
        self.root.configure(bg="#f5f5f5")
        self.build_ui()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#1a73e8", pady=16)
        header.pack(fill="x")
        tk.Label(header, text="Sistem Penentuan Mahasiswa Berprestasi",
                 font=("Helvetica", 14, "bold"), bg="#1a73e8", fg="white").pack()
        tk.Label(header, text="Fuzzy Sugeno Orde 1",
                 font=("Helvetica", 10), bg="#1a73e8", fg="#cce0ff").pack()

        main = tk.Frame(self.root, bg="#f5f5f5", padx=24, pady=16)
        main.pack(fill="both", expand=True)

        input_card = tk.LabelFrame(main, text="  Data Input Mahasiswa  ",
                                   font=("Helvetica", 10, "bold"), bg="#f5f5f5",
                                   fg="#333333", relief="solid", bd=1, padx=16, pady=12)
        input_card.pack(fill="x", pady=(0, 12))

        self.entries = {}
        fields = [
            ("IPK",            "ipk",        "0.00 - 4.00"),
            ("Prestasi Lomba", "prestasi",   "0 - 100"),
            ("Organisasi",     "organisasi", "0 - 100"),
            ("Kehadiran (%)",  "kehadiran",  "0 - 100"),
        ]
        for label, key, hint in fields:
            row = tk.Frame(input_card, bg="#f5f5f5")
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, font=("Helvetica", 10), bg="#f5f5f5",
                     fg="#333333", width=16, anchor="w").pack(side="left")
            entry = tk.Entry(row, font=("Helvetica", 10), width=12,
                             relief="solid", bd=1, fg="#222222")
            entry.pack(side="left", padx=(0, 8))
            self.entries[key] = entry
            tk.Label(row, text=hint, font=("Helvetica", 9),
                     bg="#f5f5f5", fg="#888888").pack(side="left")

        btn_frame = tk.Frame(main, bg="#f5f5f5")
        btn_frame.pack(fill="x", pady=(0, 12))
        tk.Button(btn_frame, text="Hitung", font=("Helvetica", 11, "bold"),
                  bg="#1a73e8", fg="white", activebackground="#1558b0",
                  activeforeground="white", relief="flat", padx=32, pady=8,
                  cursor="hand2", command=self.proses).pack()

        hasil_card = tk.LabelFrame(main, text="  Hasil  ",
                                   font=("Helvetica", 10, "bold"), bg="#f5f5f5",
                                   fg="#333333", relief="solid", bd=1, padx=16, pady=12)
        hasil_card.pack(fill="x", pady=(0, 12))
        self.lbl_nilai = tk.Label(hasil_card, text="-",
                                  font=("Helvetica", 28, "bold"), bg="#f5f5f5", fg="#1a73e8")
        self.lbl_nilai.pack()
        self.lbl_label = tk.Label(hasil_card, text="Masukkan data mahasiswa lalu klik Hitung",
                                  font=("Helvetica", 11), bg="#f5f5f5", fg="#555555")
        self.lbl_label.pack()

        log_card = tk.LabelFrame(main, text="  Log Proses  ",
                                 font=("Helvetica", 10, "bold"), bg="#f5f5f5",
                                 fg="#333333", relief="solid", bd=1, padx=16, pady=12)
        log_card.pack(fill="both", expand=True)
        self.log_text = tk.Text(log_card, font=("Courier", 9), bg="#ffffff",
                                fg="#333333", relief="solid", bd=1, height=14,
                                state="disabled", wrap="none")
        sy = ttk.Scrollbar(log_card, orient="vertical",   command=self.log_text.yview)
        sx = ttk.Scrollbar(log_card, orient="horizontal", command=self.log_text.xview)
        self.log_text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.log_text.pack(fill="both", expand=True)

    def tulis_log(self, teks):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.insert("end", teks)
        self.log_text.configure(state="disabled")

    def proses(self):
        try:
            ipk        = float(self.entries['ipk'].get())
            prestasi   = float(self.entries['prestasi'].get())
            organisasi = float(self.entries['organisasi'].get())
            kehadiran  = float(self.entries['kehadiran'].get())
        except ValueError:
            messagebox.showerror("Input tidak valid", "Pastikan semua field diisi dengan angka.")
            return

        if not (0 <= ipk <= 4):
            messagebox.showerror("Input tidak valid", "IPK harus antara 0.00 dan 4.00"); return
        if not (0 <= prestasi <= 100):
            messagebox.showerror("Input tidak valid", "Prestasi harus antara 0 dan 100"); return
        if not (0 <= organisasi <= 100):
            messagebox.showerror("Input tidak valid", "Organisasi harus antara 0 dan 100"); return
        if not (0 <= kehadiran <= 100):
            messagebox.showerror("Input tidak valid", "Kehadiran harus antara 0 dan 100"); return

        mu, hasil_rules, z_star, label = hitung(ipk, prestasi, organisasi, kehadiran)

        self.lbl_nilai.config(text=f"{z_star:.2f}")
        warna = {"Cukup": "#e65100", "Baik": "#1565c0", "Sangat Baik": "#2e7d32"}
        self.lbl_label.config(text=f"Tingkat Prestasi: {label}", fg=warna.get(label, "#333333"))

        x1, x2, x3, x4 = ipk/4, prestasi/100, organisasi/100, kehadiran/100
        z_linear = 35*x1 + 25*x2 + 20*x3 + 15*x4 + 5

        log = []
        log.append("=" * 60)
        log.append("FUZZIFIKASI")
        log.append("=" * 60)
        log.append(f"  IPK        = {ipk}  -> Rendah={mu['ipk_rendah']:.4f}  Sedang={mu['ipk_sedang']:.4f}  Tinggi={mu['ipk_tinggi']:.4f}")
        log.append(f"  Prestasi   = {prestasi}  -> Rendah={mu['prs_rendah']:.4f}  Sedang={mu['prs_sedang']:.4f}  Tinggi={mu['prs_tinggi']:.4f}")
        log.append(f"  Organisasi = {organisasi}  -> Rendah={mu['org_rendah']:.4f}  Sedang={mu['org_sedang']:.4f}  Tinggi={mu['org_tinggi']:.4f}")
        log.append(f"  Kehadiran  = {kehadiran}  -> Rendah={mu['had_rendah']:.4f}  Sedang={mu['had_sedang']:.4f}  Tinggi={mu['had_tinggi']:.4f}")
        log.append("")
        log.append("=" * 60)
        log.append("NORMALISASI INPUT")
        log.append("=" * 60)
        log.append(f"  x1 = {ipk} / 4   = {x1:.4f}")
        log.append(f"  x2 = {prestasi} / 100 = {x2:.4f}")
        log.append(f"  x3 = {organisasi} / 100 = {x3:.4f}")
        log.append(f"  x4 = {kehadiran} / 100 = {x4:.4f}")
        log.append("")
        log.append("=" * 60)
        log.append("FUNGSI LINEAR OUTPUT")
        log.append("=" * 60)
        log.append(f"  z = 35*{x1:.4f} + 25*{x2:.4f} + 20*{x3:.4f} + 15*{x4:.4f} + 5")
        log.append(f"    = {35*x1:.4f} + {25*x2:.4f} + {20*x3:.4f} + {15*x4:.4f} + 5")
        log.append(f"    = {z_linear:.4f}")
        log.append("")
        log.append("=" * 60)
        log.append("INFERENSI (81 rule, hanya tampil yang AKTIF)")
        log.append("=" * 60)

        pembilang = 0.0
        penyebut  = 0.0
        for nama, alpha, z, label_rule in hasil_rules:
            pembilang += alpha * z
            penyebut  += alpha
            if alpha > 0:
                log.append(f"  {nama:<5} alpha={alpha:.4f}  z={z:.4f}  -> {label_rule}")

        if penyebut == 0:
            log.append("  (tidak ada rule yang aktif)")

        log.append("")
        log.append("=" * 60)
        log.append("DEFUZZIFIKASI (Weighted Average)")
        log.append("=" * 60)
        log.append(f"  Pembilang (sum alpha*z) = {pembilang:.4f}")
        log.append(f"  Penyebut  (sum alpha)   = {penyebut:.4f}")
        if penyebut > 0:
            log.append(f"  Z* = {pembilang:.4f} / {penyebut:.4f} = {z_star:.4f}")
        else:
            log.append("  Z* = 0 (tidak ada rule yang aktif)")
        log.append("")
        log.append("=" * 60)
        log.append("HASIL AKHIR")
        log.append("=" * 60)
        log.append(f"  Z*               = {z_star:.2f}")
        log.append(f"  Tingkat Prestasi = {label}")
        log.append("=" * 60)

        self.tulis_log("\n".join(log))


if __name__ == "__main__":
    root = tk.Tk()
    app  = AplikasiFuzzy(root)
    root.mainloop()