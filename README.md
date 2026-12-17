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

## Availability, CV and project facts

- **Availability:** the "Working with me" box on the home and contact pages lives in `src/partials/availability.html`. Change the status line ("Taking on new projects") whenever it changes.
- **CV:** put a PDF at `src/files/cv.pdf` and every CV link on the site points to it. Until then they go to the Google Drive copy (set in `build.py` as `CV_FALLBACK`).
- **Project facts:** each project can have `role`, `client`, `when` and `format` lines at the top; they show as a short summary above the description.
