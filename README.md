# Ashes to Ashes: Feeding the Fires of War (1996) — parches de compatibilidad

Juego de **Corel / Deep River Publishing** (motor *Fastgraph 1.02* sobre DirectDraw).
Esta carpeta contiene **solo los parches**, no el juego: hace falta tu propia copia
del CD (`ASHES.mdf` + `ASHES.mds`) o del juego instalado.

Verificado el 11/12/2026 en Windows 10 19045: el lanzador monta la imagen y el juego
llega a la pantalla de título en ventana borderless.

## Cómo jugar

1. Copia en una carpeta el juego instalado (`ASHES.EXE`, `ASHES.CRS`, `ASHES.GID`,
   `ASHES.HLP`, `ASHLOGO.PCX`, `INTRO.PCX`, `TITLE.PCX`, carpeta `ASHES\`, ...).
2. Copia **toda** esta carpeta encima: `ddraw.dll`, `Play Ashes.bat`, `controls.cfg`.
3. Genera la imagen de CD desde tu original y deja `ashes_correct.iso` **en la carpeta
   padre** de la del juego:

   ```bat
   python patches\rebuild_iso.py ruta\al\CD\ASHES.mdf ashes_correct.iso
   ```

4. Parchea el ejecutable (crea `ASHES.EXE.orig` como copia de seguridad):

   ```bat
   python patches\apply_patches.py "carpeta_del_juego\ASHES.EXE"
   ```

5. Doble clic en **`Play Ashes.bat`**.

El lanzador monta `..\ashes_correct.iso` como unidad de CD virtual (sin permisos de
administrador) si no hay ya un volumen `ASHES` montado, y arranca `ASHES.EXE`.
`ddraw.dll` pone el juego en ventana borderless a pantalla completa por sí solo.

## Qué se rompía en Windows moderno

Tres barreras impedían ejecutarlo:

1. **La extracción del CD estaba rota.** `ASHES.mdf` usa sectores de **2448 bytes**
   (2352 de datos Mode 1 + 96 de subcanal) y los 2048 bytes útiles empiezan en **+16**
   de cada sector. Las herramientas que asumen 2048 o 2352 generan una ISO corrupta
   (nombres con basura). `patches/rebuild_iso.py` los extrae correctamente y verifica
   que la etiqueta del volumen sea `ASHES`.

2. **Comprobación de CD-ROM.** El juego enumera unidades (`GetLogicalDriveStrings` +
   `GetDriveType`) y exige el disco. Sin él: *"Please insert the Ashes to Ashes CD-ROM
   into your CD Drive."* El lanzador monta la ISO y lo satisface.

3. **`DirectDraw init failed` y cuelgue por `INT 1Ah`.**
   - DirectDraw antiguo no inicializa en Win10/11 → se añade **DDrawCompat 0.7.2**
     (`ddraw.dll`), cuyo modo por defecto es `FullscreenMode = borderless`.
   - El juego hace sus pausas leyendo el reloj de la BIOS con `INT 1Ah`; en cualquier
     Windows NT eso es *Access Violation 0xC0000005* en `ASHES.EXE+0x186E0`.
     Se reemplazan las **4 ocurrencias** de `CD 1A` por `42 90` (`inc edx; nop`), así
     la espera termina sin tocar la BIOS y el contador de tiempo sigue avanzando.

Además, el juego no permite invertir el eje vertical del ratón (su diálogo *Configure
Controls* solo ajusta sensibilidad y botones) y el *look* vertical salía invertido:
se invierte el delta en la función que lo captura, solo en gameplay (los menús usan
el cursor del sistema).

## Parches: offsets exactos

`ASHES.EXE` v3.3.0.0, offsets de fichero:

| Parche | Offset | Antes | Después |
|---|---|---|---|
| Anti-crash (×4) | `0x17AE0`, `0x17AEF`, `0x189A1`, `0x189AE` | `CD 1A` | `42 90` |
| Ratón Y | `0x11DE` (10 bytes) | `8B 4C 24 00 2B 0D A8 50 43 00` | `8B 0D A8 50 43 00 2B 4C 24 00` |

SHA-256:

| Estado | SHA-256 |
|---|---|
| Original | `7ab47ab88f292cd7f73782594484b02211f8281a56918d4a48b23a4bd4f672ab` |
| Solo anti-crash | `ce523ea37096591fb2107887ea1702206eb4478f03bff0401f77157983f1ab6f` |
| Anti-crash + ratón | `35ed93ec01189d724ecc54901b12444ef0a971f032d4d05105e0c4f03a99d9f5` |

El script se niega a tocar un ejecutable cuyo SHA-256 no sea el original o uno de los
dos parcheados.

## Ficheros

| Fichero | Qué es |
|---|---|
| `patches/apply_patches.py` | Aplica (o revierte, con `--restore`) los parches al ejecutable. `--no-mouse` omite el del ratón. |
| `patches/rebuild_iso.py` | Reconstruye `ashes_correct.iso` desde `ASHES.mdf`. |
| `ddraw.dll` | DDrawCompat 0.7.2 (wrapper DirectDraw → D3D9/11, borderless). Licencia 0BSD. |
| `Play Ashes.bat` | Lanzador: monta la ISO y arranca el juego. |

## Limitaciones

- **Ritmo de las pausas internas.** El parche convierte las esperas por BIOS en casi
  instantáneas. El bucle principal usa `timeGetTime`, así que la velocidad de juego no
  debería cambiar; solo se aceleran transiciones y esperas fijas. Si alguna animación
  va demasiado rápida, la sustitución correcta es una espera real basada en
  `timeGetTime`.
- **Depende de la ISO montada** para pasar el chequeo de CD. Un no-CD real (parchear
  la detección de unidad) queda pendiente.
- Los parches son específicos de **esta** versión de `ASHES.EXE`.
- Si lo que está invertido es el **giro horizontal**, el eje X se invierte igual en
  `0x1DD6` (usa `[0x4350a4]`).

## Notas técnicas

- PE32, subsistema GUI, 32 bits: corre en Win10/11 x64 vía WOW64 (no necesita otvdm).
- Exige modo **256 colores**; DDrawCompat emula superficies P8 sobre escritorio de 32 bits.
- Los datos de juego (`ASHES.CRS`, vídeos `.FLC`, música `.MID`) son locales; el CD solo
  se usa para el chequeo de presencia.

## Revertir

```bat
python patches\apply_patches.py --restore "carpeta_del_juego\ASHES.EXE"
```

y borra `ddraw.dll` de la carpeta del juego.
