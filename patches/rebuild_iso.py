#!/usr/bin/env python3
"""Reconstruye una ISO 9660 valida a partir de ASHES.mdf (CD original, 1996).

Uso:
    python rebuild_iso.py ASHES.mdf [salida.iso]

El .mdf del disco usa sectores de 2448 bytes: 2352 de datos (Mode 1) + 96 de
subcanal. Los 2048 bytes utiles empiezan en +16 de cada sector. Las herramientas
habituales asumen 2048 o 2352 y producen una ISO corrupta. Aqui se extrae el
payload de cada sector al vuelo, sin cargar el fichero entero en memoria.
"""

import sys
from pathlib import Path

SECTOR = 2448
DATA_OFFSET = 16
USER = 2048
LABEL_OFFSET = 16 * USER + 40  # campo volumen_id del Volume Descriptor Primario


def layout(size: int):
    """(tamano de sector, offset de datos, descripcion) segun el tamano del fichero."""
    if size % SECTOR == 0:
        return SECTOR, DATA_OFFSET, "2448 (2352 Mode 1 + 96 subcanal)"
    if size % 2352 == 0:
        return 2352, DATA_OFFSET, "2352 (Mode 1 crudo)"
    if size % USER == 0:
        return USER, 0, "2048 (ya es ISO)"
    return None


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2

    mdf = Path(args[0])
    out = Path(args[1]) if len(args) > 1 else mdf.with_name("ashes_correct.iso")
    if not mdf.is_file():
        print(f"No existe {mdf}")
        return 2

    size = mdf.stat().st_size
    spec = layout(size)
    if not spec:
        print(f"Tamano no reconocido: {size} bytes")
        return 1
    stride, offset, desc = spec
    print(f"{mdf.name}: {size} bytes, sectores {desc}")
    print(f"Salida: {out}")

    if stride == USER and offset == 0:
        out.write_bytes(mdf.read_bytes())
    else:
        with mdf.open("rb") as src, out.open("wb") as dst:
            while True:
                block = src.read(stride)
                if not block:
                    break
                dst.write(block[offset:offset + USER])

    with out.open("rb") as f:
        f.seek(LABEL_OFFSET)
        label = f.read(32).decode("ascii", "replace").rstrip()

    print(f"Etiqueta de volumen: '{label}'")
    if label != "ASHES":
        print("Aviso: la etiqueta no es ASHES; el juego puede no aceptar esta imagen.")
        return 1
    print(f"OK ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
