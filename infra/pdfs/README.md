# Printable guide PDFs

Builders for the PDFs in `assets/docs/` (reportlab + Pillow, DejaVu fonts). `infra/` is excluded from the Jekyll build.

## Firmware guides → `assets/docs/firmware/*.pdf`

Ten guides: repeater new / update over USB / update over the air, companion new / update, each for ESP32 and nRF52.

```
cd infra/pdfs/firmware
python3 annotate.py            # raw/*.png (flasher.meshcore.io screenshots) → shots/*.png with orange marks
python3 build.py ../../../assets/docs/firmware ../../../assets/images/logo.png shots
```

Screenshots were taken at a 440 px-wide viewport (800 px images). Mark coordinates in `annotate.py` are in image pixels. Retake them when the flasher's layout changes.

## Regions guide → `assets/docs/MeshCore-Repeater-Regions.pdf`

```
cd infra/pdfs/regions
python3 build.py ../../../assets/docs/MeshCore-Repeater-Regions.pdf ../../../assets/images/logo.png shots
```
