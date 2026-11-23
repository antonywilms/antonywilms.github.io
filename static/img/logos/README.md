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
| `electrolux-group.png` | Electrolux Group | Copied from a third-party public website; original source not recorded | 2026-11-22 | Official file; Electrolux Group brand rules | provisional |
| `volvo.svg` | Volvo Group | SVG Repo, copied from a third-party public website | 2026-11-22 | Official Volvo Group file; brand rules | provisional |
| `ufpr.png` | Federal University of Paraná (UFPR) | Public SVG collection on GitHub (`detain/svg-logos`) | 2026-11-22 | File from UFPR's brand manual | provisional |
| `bme.png` | Budapest University of Technology and Economics (BME) | BME research-group template repository (`ftsrg/templates`, `bme-1782-logo`) | 2026-11-22 | Confirm the usage terms | provisional |
| `fgv.png` | Fundação Getulio Vargas (FGV) | Cropped from a third-party repository's "FGV Conhecimento" SVG | 2026-11-22 | File from FGV's brand manual | provisional |

X1 Tecnologias has no official logo and stays as text only (D17).
