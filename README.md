# AI LAB

Independent personal robotics and AI laboratory by Pablo Nieto Pareja, Albacete, Spain.

## Development

Python 3.12+ is the only build requirement. Run `python build.py`. The output is in `dist/`. For a local preview using the production path, create a temporary parent directory, copy dist into its ai-lab subdirectory, and run `python -m http.server 8000 --directory <parent>`. Open http://localhost:8000/ai-lab/es/.

## Updating content

- `src/data/hardware.json`: each item has an ID, Spanish and English name/purpose, category, priority, target (null when conditional), available (confirmed receipts only), status and compatibility. Use non-negative integer quantities. Statuses: searching, available, planned, building, operational, complete.
- `src/data/projects.json`: bilingual title, description and verifiable result, technology and public GitHub repository slug. Add corresponding WebP to public/images.
- `src/data/milestones.json`: bilingual phase and actual status.
- `src/data/updates.json`: ISO date, bilingual title and body.
- `src/data/configuration.json`: public contact, links, base and site URL. Funding is disabled until explicitly approved.
- `public/documents/`: replace both approved final dossiers; keep filenames stable.
- `build.py` and `src/presentation.py`: shared static markup, bilingual copy and content validation. The inventory table and its mobile layout use the same rendered data.

## Orbital Engineering

- `public/style.css`: light and dark tokens, Space Grotesk display type, Inter body type and IBM Plex Mono for specifications and dates.
- `public/brand/`: four original SVGs supplied by Pablo. Keep them byte-for-byte, including masks and transparency. The header and footer use monochrome black in light mode and purple/white in dark mode. The build preserves the legacy favicon and social-image URLs as aliases.
- `src/figures/`: inline SVG originals for the conceptual compute node and proposed Ethernet-linked systems. Hairline projection was used to author the geometry. Geometry, labels and interaction can be edited independently. The raster previews in `public/images/social-{es,en}.png` use the official purple/white logo at 1200 × 630.
- `public/theme.js` applies the stored preference before paint. `public/app.js` handles navigation, filters, tabs, email preparation and clipboard. The email form performs no network submission. With JavaScript disabled, the full inventory, both architecture descriptions and the direct email link remain available.
- `public/motion.js` manages scoped hero, project, chart and architecture animations. GSAP and ScrollTrigger are vendored at **3.13.0**. The build requires no Node dependencies, package installation or CDN. Reduced motion skips the choreography and pointer interaction.

The local WOFF2 fonts come from [Google Fonts](https://fonts.google.com/) with their SIL Open Font License notices in `public/fonts/`. GSAP's original version and license notices are retained in `public/vendor/`; see the [GSAP Standard License](https://gsap.com/standard-license/). Original project photographs and screenshots retain their respective rights.

No percentage is calculated for unspecified targets. Inventory quantities refer to confirmed receipts; privately owned equipment is described separately.

## Publication

GitHub Pages source must be set to GitHub Actions. Push to main to run the build and deploy workflow. Inspect the Actions run and public URLs /ai-lab/es/ and /ai-lab/en/.

The site has no tracking, server form storage, paid dependencies or remotely loaded fonts. The contact form generates an email locally.

The dossiers and project screenshots are supplied by the author. Third-party products and trademarks are associated with their respective owners; no blanket asset license is applied.
