# michaelc.co

## Folders

- `src/pages/` – the main pages (home, CV, work, how I work, contact)
- `src/projects/` – one file per portfolio project. The number at the start sets the order.
- `src/images/` – all images
- `src/css/style.css` – colours, fonts, spacing (the variables at the top)
- `build.py` – turns `src/` into the finished site in `dist/`

## Preview

```bash
python3 build.py --serve
```

Then open http://localhost:8000.

## Add a project

1. Put the images in `src/images/` (a square-ish thumbnail and a main image, or one image for both).
2. Copy a file in `src/projects/`, e.g. `08-new-project.html`, and edit the top lines:

```
title: Client – Project name
slug: client-project          ← becomes michaelc.co/work/client-project/
thumb: client-project-thumb.webp
image: client-project.webp
image_alt: A short description of the image
---
<p>Your text…</p>
```

3. Run `python3 build.py`. The grid, project page and Previous/Next links update automatically.
