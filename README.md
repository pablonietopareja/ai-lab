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
- `public/brand/`: four original SVGs supplied by Pablo. Keep them byte-for-byte, including masks and transparency. The header, footer and favicon use red/black in light mode and purple/white in dark mode. The build maintains the legacy favicon and social-image paths. The 1200 × 630 social previews use the original purple/white logo.
- `src/mechanics.py`: common isometric projection and vector faces for the rack and tower. Each `Part` defines its key, geometry, category, assembled anchor, release vector, final displacement and timeline offset. The final point is derived from the anchor and displacement. The part list defines back-to-front painting order. Coordinates are drawing units.
- `src/assemblies.py`: Spanish and English labels, descriptions and shared inspection controls. The build checks that every drawn part has a matching description. Both drawing instances call the same rack geometry and have separate control IDs.
- `public/theme.js` applies the stored preference before paint. `public/app.js` handles navigation, filters, tabs, email preparation and clipboard. The email form performs no network submission. With JavaScript disabled, the full inventory, both architecture descriptions and the direct email link remain available.
- `public/assembly.js` owns each drawing’s state. It creates one GSAP timeline per instance on first use. Release comes before placement, camera fitting and guide emphasis. Reverse playback starts from the current playhead. Mouse motion, touch controls and the keyboard-accessible selector share the state. Reduced motion and the GSAP-free fallback update positions immediately.
- `public/motion.js` manages one-time section entrances, project batches, chart motion and desktop magnetic CTAs. SplitText wraps headings with line masks on entry, rebuilds them in `onSplit()` while active and restores the original heading after the reveal. Fast scrolling and direct section links bypass the effect. GSAP Core, ScrollTrigger and SplitText are all pinned to **3.13.0**. The build requires no Node installation or CDN.

To extend a drawing, add the part in `rack()` or `workstation()`, supply its key and both languages in the matching catalog, then run `python build.py`. Set the release along the mounting axis. Adjust the final spatial clearance so the projected piece stays separate from neighbouring pieces. Verify both camera poses inside `VIEWBOX` and retest both rack instances, inspection, fast reversal and reduced motion.

The local WOFF2 fonts come from [Google Fonts](https://fonts.google.com/) with their SIL Open Font License notices in `public/fonts/`. GSAP's original version and license notices are retained in `public/vendor/`; see the [GSAP Standard License](https://gsap.com/standard-license/). Original project photographs and screenshots retain their respective rights.

No percentage is calculated for unspecified targets. Inventory quantities refer to confirmed receipts; privately owned equipment is described separately.

## Publication

GitHub Pages source must be set to GitHub Actions. Push to main to run the build and deploy workflow. Inspect the Actions run and public URLs /ai-lab/es/ and /ai-lab/en/.

The site has no tracking, server form storage, paid dependencies or remotely loaded fonts. The contact form generates an email locally.

The dossiers and project screenshots are supplied by the author. Third-party products and trademarks are associated with their respective owners; no blanket asset license is applied.
