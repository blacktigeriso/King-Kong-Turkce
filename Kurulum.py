"""King Kong Recompiled Türkçe yama kurucusu. Python 3.9+ ve Git gerekir."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parent
PATCH = ROOT / "patches/king-kong-v2.1.5.patch"
UI = ROOT / "patches/turkish-ui.tsv"
DELTA = ROOT / "patches/kkmaps.delta.z"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(source, *args, quiet=False):
    return subprocess.run(
        ["git", "-C", str(source), *map(str, args)],
        capture_output=quiet, text=quiet, check=False
    )


def source_patch(source, reverse, check):
    if not (source / "kk/src/launcher_text.cpp").is_file():
        raise ValueError("Kaynak klasöründe kk/src/launcher_text.cpp bulunamadı.")
    args = ["apply", "--whitespace=nowarn"]
    if reverse:
        args.append("--reverse")
    result = git(source, *args, "--check", PATCH, quiet=True)
    if result.returncode:
        opposite = ["apply", "--whitespace=nowarn", "--check"]
        if not reverse:
            opposite.append("--reverse")
        if git(source, *opposite, PATCH, quiet=True).returncode == 0 and not reverse:
            print("Kaynak yaması zaten uygulanmış.")
            return
        raise ValueError("Kaynak yaması bu sürümle eşleşmedi. v2.1.5 temiz kaynağını kullanın.\n" + result.stderr)
    if check:
        print("Kaynak yaması uyumlu.")
        return
    result = git(source, *args, PATCH, quiet=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    print("Kaynak yaması geri alındı." if reverse else "Kaynak yaması uygulandı. Şimdi oyunu yeniden derleyin.")


def decode(old, ops):
    parts = []
    for op in ops:
        if op[0] == "c":
            start, size = op[1:]
            if start < 0 or size < 0 or start + size > len(old):
                raise ValueError("Geçersiz delta aralığı.")
            parts.append(old[start:start+size])
        elif op[0] == "a":
            parts.append(base64.b85decode(op[1]))
        else:
            raise ValueError("Bilinmeyen delta işlemi.")
    return b"".join(parts)


def read_at(file, offset, size):
    file.seek(offset)
    data = file.read(size)
    if len(data) != size:
        raise ValueError("Arşiv beklenenden kısa.")
    return data


def game_running():
    if os.name != "nt":
        return False
    import ctypes
    from ctypes import wintypes
    class Entry(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD), ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD), ("szExeFile", wintypes.WCHAR * 260),
        ]
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    for name in ("Process32FirstW", "Process32NextW"):
        getattr(kernel, name).argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.CreateToolhelp32Snapshot(2, 0)
    if handle == ctypes.c_void_p(-1).value:
        raise OSError("Çalışan işlemler denetlenemedi.")
    try:
        entry = Entry()
        entry.dwSize = ctypes.sizeof(entry)
        ok = kernel.Process32FirstW(handle, ctypes.byref(entry))
        if not ok:
            raise OSError("Çalışan işlemler listelenemedi.")
        while ok:
            if entry.szExeFile.lower() == "king_kong.exe":
                return True
            ok = kernel.Process32NextW(handle, ctypes.byref(entry))
        return False
    finally:
        kernel.CloseHandle(handle)


def game_patch(game, restore, check):
    archive = game / "game/KKMaps.bf"
    if not archive.is_file():
        raise ValueError("Oyun klasöründe game/KKMaps.bf bulunamadı.")
    if not check and game_running():
        raise ValueError("Önce King Kong oyununu kapatın.")
    payload = json.loads(zlib.decompress(DELTA.read_bytes()))
    if payload["format"] != 1 or archive.stat().st_size != payload["archive_size"]:
        raise ValueError("Arşiv boyutu desteklenen sürümle eşleşmiyor.")
    records = payload["records"]
    backup = game / ".king-kong-tr-backup"
    backup_file = backup / "slots.json.z"
    ui_target = game / "turkish-ui.tsv"
    with archive.open("rb") as f:
        current = [read_at(f, r["offset"], r["size"]) for r in records]
    hashes = [digest(data) for data in current]
    is_old = all(h == r["old_sha256"] for h, r in zip(hashes, records))
    is_new = all(h == r["new_sha256"] for h, r in zip(hashes, records))
    if not (is_old or is_new):
        raise ValueError("Arşiv farklı veya kısmen yamalı. Hiçbir değişiklik yapılmadı.")
    if check:
        print("Arşiv doğrulandı: " + ("yamalı" if is_new else "orijinal"))
        return
    if restore:
        if not backup_file.is_file():
            raise ValueError("Geri alma yedeği bulunamadı.")
        saved = json.loads(zlib.decompress(backup_file.read_bytes()))
        original = [base64.b85decode(s) for s in saved]
        if len(original) != len(records) or any(
            len(d) != r["size"] or digest(d) != r["old_sha256"] for d, r in zip(original, records)
        ):
            raise ValueError("Yedek doğrulanamadı.")
        if not is_new and not is_old:
            raise ValueError("Arşiv geri alınamaz.")
        with archive.open("r+b") as f:
            for r, data in zip(records, original):
                f.seek(r["offset"]); f.write(data)
            f.flush(); os.fsync(f.fileno())
        if (backup / "ui-old.tsv").exists():
            shutil.copyfile(backup / "ui-old.tsv", ui_target)
        elif (backup / "ui-absent").exists() and ui_target.exists() and ui_target.read_bytes() == UI.read_bytes():
            ui_target.unlink()
        print("Arşiv geri alındı. Yedek klasörü korundu. Kaynak yamayı ayrıca geri alabilirsiniz.")
        return
    if not (game / "king_kong.exe").is_file():
        raise ValueError("king_kong.exe bulunamadı. Derlenmiş oyun klasörünü seçin.")
    if is_new:
        if not backup_file.exists():
            raise ValueError("Arşiv zaten yamalı; geri alma yedeği yok. Üzerine yazılmadı.")
        shutil.copyfile(UI, ui_target)
        print("Arşiv zaten yamalı. Arayüz sözlüğü güncellendi.")
        return
    if backup.exists():
        raise ValueError("Önceki yedek klasörü mevcut. İçeriğini kontrol edip başka yere taşıyın.")
    replacement = [decode(old, r["ops"]) for old, r in zip(current, records)]
    if any(len(d) != r["size"] or digest(d) != r["new_sha256"] for d, r in zip(replacement, records)):
        raise ValueError("Yama doğrulanamadı.")
    backup.mkdir()
    backup_file.write_bytes(zlib.compress(json.dumps(
        [base64.b85encode(d).decode("ascii") for d in current], separators=(",", ":")
    ).encode(), 9))
    if ui_target.exists():
        shutil.copyfile(ui_target, backup / "ui-old.tsv")
    else:
        (backup / "ui-absent").touch()
    try:
        with archive.open("r+b") as f:
            for r, data in zip(records, replacement):
                f.seek(r["offset"]); f.write(data)
            f.flush(); os.fsync(f.fileno())
        with archive.open("rb") as f:
            if any(digest(read_at(f, r["offset"], r["size"])) != r["new_sha256"] for r in records):
                raise IOError("Yazma doğrulaması başarısız.")
        shutil.copyfile(UI, ui_target)
    except Exception:
        with archive.open("r+b") as f:
            for r, data in zip(records, current):
                f.seek(r["offset"]); f.write(data)
            f.flush(); os.fsync(f.fileno())
        if (backup / "ui-old.tsv").exists():
            shutil.copyfile(backup / "ui-old.tsv", ui_target)
        elif ui_target.exists():
            ui_target.unlink()
        raise
    print("Oyun arşivi ve arayüz sözlüğü uygulandı. Yedek: " + str(backup))
    print("Türkçe kod için kaynak yamasıyla derlenmiş king_kong.exe gerekir.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--source", type=Path, help="v2.1.5 kaynak klasörü")
    group.add_argument("--game", type=Path, help="Derlenmiş oyun klasörü")
    parser.add_argument("--restore", action="store_true", help="Yamayı geri al")
    parser.add_argument("--check", action="store_true", help="Yalnızca doğrula")
    args = parser.parse_args()
    try:
        if args.source:
            source_patch(args.source.resolve(), args.restore, args.check)
        else:
            game_patch(args.game.resolve(), args.restore, args.check)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print("Hata:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
