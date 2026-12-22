# lnkh.xyz

Source for [lnkh.xyz](https://lnkh.xyz), the studio of Lester Ng Kim Ho: a workshop and lab for software, tools, experiments and notes.

## Status

- Plain static HTML with no build step.
- Hosted on Cloudflare Workers. The `main` branch is the production branch.
- Pages: Home (`index.html`), About (`about/`), Projects (`projects/`) and Contact (`contact/`). The menu and its mobile behaviour match lesterngkimho.my. `/notes` is planned, not built.
- Games: Simple Sudoku (`games/simplesudoku/`, in development) with its `privacy/` and `terms/`. Legal pages mirror the package name `xyz.lnkh.games.<game>`; apps use `apps/<app>/`. The privacy page carries English and Bahasa Malaysia; keep its English text in step with the policy inside the app.

## Preview locally

Any static file server works, for example:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Where to edit

- **Pages:** each page repeats the same header, footer and menu. Change all of them when you add or rename a page. The footer has the copyright line and a credit line.
- **Menu behaviour:** `assets/js/nav.js` (mobile hamburger), `assets/js/theme.js` (light and dark).
- **Styles:** `assets/css/style.css`. Colours are CSS variables at the top, and the header toggle switches light and dark (falling back to the system setting). The stylesheet shares its layout and theme system with lesterngkimho.my, with an indigo-blue accent.
- **Fonts:** Monaspace Neon (body) and Xenon (headings), self-hosted from `assets/fonts/` under the SIL Open Font License (see `assets/fonts/LICENSE-monaspace.txt`). Deliberately rougher than the personal site, which uses Monaspace Argon.
- **Monogram:** `assets/logo.svg` (the cube monogram) is the header mark, used as a mask so it follows the accent colour. `assets/img/` holds the PNG versions used for the Open Graph image and the touch icon.

## Links and accounts

- Personal website: https://lesterngkimho.my
- GitHub: https://github.com/lesterngkimho
- Threads: https://www.threads.com/@lnkh.xyz
- Facebook: https://www.facebook.com/lnkh.xyz
- Instagram: https://www.instagram.com/lnkh.xyz

## Domains

- `lnkh.xyz`: canonical domain (apex).
- `lesterngkimho.my`: personal site, from the `lesterngkimho.github.io` repository.

Planning notes are kept outside this repository and are not published here.
