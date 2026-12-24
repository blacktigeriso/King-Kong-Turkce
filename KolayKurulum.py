"""King Kong Türkçe yama için Windows kurucusu."""
import bz2
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import Kurulum

OLD = "3402830d2a81b125a935fd4829b4fc851cf25371f636dcf009b40f3034b1e28b"
NEW = "69e3f5c51835b0ba3d710578422ddbae5c63325a14fa037bc4183a1239896113"
LOCAL = "9b2f2e97b38888ce9fa30ef2e0749f1f197e07ad3dcb577936a863d4a8625a69"
EXE_PATCH = Kurulum.ROOT / "patches/king_kong_v215.bsdiff"


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def signed(data):
    if len(data) != 8:
        raise ValueError("Geçersiz EXE yaması.")
    value = int.from_bytes(data, "little")
    return -(value & ((1 << 63) - 1)) if value >> 63 else value


def patch_exe(original, patch):
    data = patch.read_bytes()
    if data[:8] != b"BSDIFF40":
        raise ValueError("Geçersiz EXE yaması.")
    ctrl_size, diff_size, size = (signed(data[i:i+8]) for i in (8, 16, 24))
    if min(ctrl_size, diff_size, size) < 0 or size > 200 * 1024 * 1024:
        raise ValueError("Geçersiz EXE yaması boyutu.")
    control = bz2.decompress(data[32:32+ctrl_size])
    diff = bz2.decompress(data[32+ctrl_size:32+ctrl_size+diff_size])
    extra = bz2.decompress(data[32+ctrl_size+diff_size:])
    old = original.read_bytes()
    out = bytearray(size)
    cp = dp = ep = oldpos = newpos = 0
    while newpos < size:
        if cp + 24 > len(control):
            raise ValueError("Eksik EXE yaması.")
        x, y, z = (signed(control[i:i+8]) for i in (cp, cp+8, cp+16))
        cp += 24
        if min(x, y) < 0 or newpos + x + y > size or dp + x > len(diff) or ep + y > len(extra):
            raise ValueError("Geçersiz EXE yaması aralığı.")
        out[newpos:newpos+x] = diff[dp:dp+x]
        start = max(0, -oldpos)
        end = min(x, len(old) - oldpos)
        for i in range(start, end):
            out[newpos+i] = (out[newpos+i] + old[oldpos+i]) & 255
        newpos += x
        oldpos += x
        dp += x
        out[newpos:newpos+y] = extra[ep:ep+y]
        newpos += y
        ep += y
        oldpos += z
    if hashlib.sha256(out).hexdigest() != NEW:
        raise ValueError("Oluşturulan EXE doğrulanamadı.")
    return out


def replace_bytes(path, data):
    fd, name = tempfile.mkstemp(prefix=".kk-tr-", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def manifest_update(manifest, old_hash, new_hash, new_size):
    data = manifest.read_bytes()
    pattern = rb"(?m)^([0-9a-fA-F]{64}) [0-9]+ king_kong\.exe(?=\r?$)"
    matches = list(re.finditer(pattern, data))
    if len(matches) != 1 or matches[0].group(1).decode().lower() != old_hash:
        raise ValueError("kk-files.txt EXE kaydı eşleşmiyor. Hiçbir değişiklik yapılmadı.")
    m = matches[0]
    return data[:m.start()] + f"{new_hash} {new_size} king_kong.exe".encode() + data[m.end():]


def install(game):
    if Kurulum.game_running():
        raise ValueError("Önce oyunu kapatın.")
    exe = game / "king_kong.exe"
    if not exe.is_file():
        raise ValueError("king_kong.exe bulunan oyun klasörünü seçin.")
    h = file_hash(exe)
    if h in (NEW, LOCAL):
        raise ValueError("Bu EXE zaten Türkçeleştirilmiş. Yeniden uygulanmadı.")
    if h != OLD:
        raise ValueError("EXE desteklenen temiz v2.1.5 dosyasıyla eşleşmiyor. Dosyalar değiştirilmedi.")
    Kurulum.game_patch(game, False, True)
    backup = game / ".king-kong-tr-exe-backup"
    if backup.exists() or (game / ".king-kong-tr-backup").exists():
        raise ValueError("Önceki yedek klasörü mevcut. Geri alma durumunu kontrol edin.")
    manifest = game / "kk-files.txt"
    result = patch_exe(exe, EXE_PATCH)
    updated = manifest_update(manifest, OLD, NEW, len(result)) if manifest.exists() else None
    backup.mkdir()
    shutil.copy2(exe, backup / exe.name)
    if manifest.exists():
        shutil.copy2(manifest, backup / manifest.name)
    archive_done = False
    try:
        Kurulum.game_patch(game, False, False)
        archive_done = True
        replace_bytes(exe, result)
        if updated is not None:
            replace_bytes(manifest, updated)
        if file_hash(exe) != NEW:
            raise ValueError("EXE doğrulaması başarısız.")
    except BaseException:
        replace_bytes(exe, (backup / exe.name).read_bytes())
        if (backup / manifest.name).exists():
            replace_bytes(manifest, (backup / manifest.name).read_bytes())
        if archive_done:
            Kurulum.game_patch(game, True, False)
        raise


def restore(game):
    if Kurulum.game_running():
        raise ValueError("Önce oyunu kapatın.")
    exe = game / "king_kong.exe"
    backup = game / ".king-kong-tr-exe-backup"
    if not exe.is_file() or file_hash(exe) not in (NEW, OLD):
        raise ValueError("Mevcut EXE bu kurucuyla eşleşmiyor.")
    original = backup / "king_kong.exe"
    if not original.is_file() or file_hash(original) != OLD:
        raise ValueError("Doğrulanmış EXE yedeği bulunamadı.")
    Kurulum.game_patch(game, True, True)
    Kurulum.game_patch(game, True, False)
    replace_bytes(exe, original.read_bytes())
    manifest = backup / "kk-files.txt"
    if manifest.exists():
        replace_bytes(game / manifest.name, manifest.read_bytes())


def main():
    root = tk.Tk()
    root.title("King Kong Türkçe Yama")
    root.geometry("560x210")
    root.resizable(False, False)
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="King Kong Recompiled • Türkçe Yama", font=("Segoe UI", 15, "bold")).pack(anchor="w")
    ttk.Label(frame, text="Oyun kapalıyken king_kong.exe bulunan klasörü seçin.").pack(anchor="w", pady=(5, 12))
    row = ttk.Frame(frame)
    row.pack(fill="x")
    path = tk.StringVar()
    ttk.Entry(row, textvariable=path, width=56).pack(side="left", fill="x", expand=True)
    def browse():
        chosen = filedialog.askdirectory(parent=root, title="Oyun klasörünü seçin")
        if chosen:
            path.set(chosen)
    ttk.Button(row, text="Gözat", command=browse).pack(side="left", padx=(8, 0))
    def run(action):
        if not path.get().strip():
            messagebox.showerror("Hata", "Oyun klasörünü seçin.", parent=root)
            return
        if action == install and not messagebox.askyesno("Kurulum", "Türkçe yama uygulansın mı? Orijinal dosyalar yedeklenir.", parent=root):
            return
        if action == restore and not messagebox.askyesno("Geri al", "Yedeklerden orijinal dosyalara dönülsün mü?", parent=root):
            return
        root.config(cursor="wait")
        root.update_idletasks()
        try:
            action(Path(path.get()).resolve())
            messagebox.showinfo("Tamamlandı", "Türkçe yama kuruldu." if action == install else "Orijinal dosyalar geri yüklendi. Yedek klasörleri korundu.", parent=root)
        except Exception as error:
            messagebox.showerror("İşlem durduruldu", str(error), parent=root)
        finally:
            root.config(cursor="")
    buttons = ttk.Frame(frame)
    buttons.pack(anchor="e", pady=16)
    ttk.Button(buttons, text="Yamayı kur", command=lambda: run(install)).pack(side="left", padx=4)
    ttk.Button(buttons, text="Geri al", command=lambda: run(restore)).pack(side="left", padx=4)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--verify-exe":
        report = Path(sys.argv[3])
        try:
            original = Path(sys.argv[2])
            if file_hash(original) != OLD:
                raise ValueError("Başlangıç EXE özeti eşleşmiyor.")
            result = patch_exe(original, EXE_PATCH)
            report.write_text("OK " + hashlib.sha256(result).hexdigest(), encoding="utf-8")
        except Exception as error:
            report.write_text("ERROR " + str(error), encoding="utf-8")
            sys.exit(1)
    else:
        main()
