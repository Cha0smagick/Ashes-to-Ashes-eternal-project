#!/usr/bin/env python3
"""Parches de compatibilidad para ASHES.EXE (Ashes to Ashes, 1996, v3.3.0.0).

Uso:
    python apply_patches.py                       # parchea .\\ASHES.EXE (ambos parches)
    python apply_patches.py ruta\\ASHES.EXE       # otro ejecutable
    python apply_patches.py --no-mouse            # solo el anti-crash
    python apply_patches.py --restore             # vuelve al original desde ASHES.EXE.orig

Que hace:
  1. Anti-crash  : 4 x `INT 1Ah` (CD 1A) -> `42 90` (inc edx; nop). El juego lee el
                   reloj de la BIOS para sus pausas; en Windows NT provoca
                   Access Violation 0xC0000005 en ASHES.EXE+0x186E0.
  2. Raton (Y)   : invierte el delta vertical del gameplay
                   (`mov ecx,[esp]; sub ecx,[0x4350a8]` -> `mov ecx,[0x4350a8]; sub ecx,[esp]`).

Solo toca esta version del ejecutable: si el SHA-256 no coincide, se niega a escribir.
"""

import hashlib
import shutil
import sys
from pathlib import Path

# SHA-256 de ASHES.EXE v3.3.0.0 sin parchear (y resultados esperados).
HASH_ORIG = "7ab47ab88f292cd7f73782594484b02211f8281a56918d4a48b23a4bd4f672ab"
HASH_ANTICRASH = "ce523ea37096591fb2107887ea1702206eb4478f03bff0401f77157983f1ab6f"
HASH_FULL = "35ed93ec01189d724ecc54901b12444ef0a971f032d4d05105e0c4f03a99d9f5"

# (offset, bytes esperados, bytes parcheados)
ANTICRASH = [
    (0x17AE0, b"\xCD\x1A", b"\x42\x90"),
    (0x17AEF, b"\xCD\x1A", b"\x42\x90"),
    (0x189A1, b"\xCD\x1A", b"\x42\x90"),
    (0x189AE, b"\xCD\x1A", b"\x42\x90"),
]
MOUSE = [
    (0x11DE, b"\x8B\x4C\x24\x00\x2B\x0D\xA8\x50\x43\x00",
             b"\x8B\x0D\xA8\x50\x43\x00\x2B\x4C\x24\x00"),
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def apply(exe: Path, patches, label: str) -> bool:
    data = bytearray(exe.read_bytes())
    changed = 0
    for offset, old, new in patches:
        current = bytes(data[offset:offset + len(old)])
        if current == new:
            print(f"  [=] {label} @0x{offset:X}: ya parcheado")
        elif current == old:
            data[offset:offset + len(old)] = new
            print(f"  [+] {label} @0x{offset:X}: {old.hex(' ')} -> {new.hex(' ')}")
            changed += 1
        else:
            print(f"  [!] {label} @0x{offset:X}: bytes inesperados {current.hex(' ')}")
            return False
    if changed:
        exe.write_bytes(data)
    return True


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    exe = Path(args[0]) if args else Path("ASHES.EXE")

    if not exe.is_file():
        print(f"No existe {exe}")
        return 2

    backup = exe.with_name(exe.name + ".orig")

    if "--restore" in flags:
        if not backup.is_file():
            print(f"No hay copia original: {backup}")
            return 2
        shutil.copyfile(backup, exe)
        print(f"Restaurado {exe.name} desde {backup.name}")
        return 0

    data = exe.read_bytes()
    digest = sha256(data)

    if digest == HASH_ORIG:
        if not backup.is_file():
            shutil.copyfile(exe, backup)
            print(f"Copia de seguridad: {backup.name}")
    elif digest in (HASH_ANTICRASH, HASH_FULL):
        print("El ejecutable ya esta parcheado; se reverifican las posiciones.")
        if not backup.is_file():
            print(f"Aviso: falta {backup.name}; --restore no estara disponible.")
    else:
        print(f"SHA-256 no reconocido: {digest}")
        print("No es ASHES.EXE v3.3.0.0 (1996). No se modifica nada.")
        return 1

    ok = apply(exe, ANTICRASH, "anti-crash")
    if ok and "--no-mouse" not in flags:
        ok = apply(exe, MOUSE, "raton Y")
    if not ok:
        print("Parche abortado; el ejecutable queda como estaba.")
        return 1

    final = sha256(exe.read_bytes())
    expected = HASH_ANTICRASH if "--no-mouse" in flags else HASH_FULL
    print(f"SHA-256 final: {final}")
    print("OK" if final == expected else "Aviso: el resultado no coincide con el esperado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
