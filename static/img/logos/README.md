# Organisation logos

Logos of the employers, schools and projects on the experience cards and the timeline
(ADR-0010, which extends plan decision D17). They identify an organisation and are never
decoration. Each logo sits in a tile beside the organisation's name in text, with the name as its
`alt` text. They are never shown as a "trusted by" row.

**Status.** `provisional` means the file is good enough for local work but **not cleared for
publication**. `manage.py build_static` reads the last column of the table below and refuses to
build while any row says `provisional`. Before launch, replace each file with the
organisation's official one (SVG where one exists), check its brand rules, and change the row
to `official`, giving the new source and date.

**This table is read by the build, and it fails closed.** Every file in this folder needs exactly
one row, written as the rows below are: both outer pipes, the file name in backticks, six cells,
and a status of `official` or `provisional`. A file without a row, a row without a file, a row
the build cannot read, or a missing README stops every build, even the quality gate's. Keep
pipes out of the text above and below the table.

| File | Organisation | Source | Added | Before launch | Status |
| --- | --- | --- | --- | --- | --- |
| `electrolux-group.svg` | Electrolux Group | The logotype on electroluxgroup.com (`wp-content/themes/electrolux_2023/assets/images/logo-blue-2022.svg`), the same artwork as the official download at electroluxgroup.com/en/images/logotype/, which offers only EPS and a square PNG | 2026-12-01 | Done: official artwork, unchanged | official |
| `volvo.svg` | Volvo Group | The logotype on volvogroup.com (site header, `logo-volvo-group.svg`); the group's media bank offers no public download | 2026-12-01 | Done: official artwork, unchanged | official |
| `ufpr.webp` | Federal University of Paraná (UFPR) | UFPR's brand manual page (ufpr.br/sucom/manual-de-marca/, `ufpr_1000.jpg`), cropped to the artwork and resized to 640 px wide | 2026-12-01 | Done: official artwork, unchanged design | official |
| `bme.png` | Budapest University of Technology and Economics (BME) | BME's identity elements page (bme.hu/en/identity_elements, `BME LOGO_2025.zip`, horizontal colour), cropped to the artwork | 2026-12-01 | Done: official artwork, unchanged design | official |
| `fgv.svg` | Fundação Getulio Vargas (FGV) | The logotype on portal.fgv.br (`sites/default/files/logo.svg`); FGV publishes no brand download | 2026-12-01 | Done: official artwork, unchanged | official |

Each logo is shown only beside the organisation's name, as a factual reference to where Antony
worked or studied, never as an endorsement (Antony's decision, 2026-12-01). Crops only remove
the white margin around the artwork; the tile gives the clear space.

X1 Tecnologias has no official logo and stays as text only (D17).
