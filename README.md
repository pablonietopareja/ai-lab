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
- `build.py`: templates and bilingual copy. `public/style.css` and `public/app.js` contain the presentation and local interactions.

No percentage is calculated for unspecified targets. Inventory quantities refer to confirmed receipts; privately owned equipment is described separately.

## Publication

GitHub Pages source must be set to GitHub Actions. Push to main to run the build and deploy workflow. Inspect the Actions run and public URLs /ai-lab/es/ and /ai-lab/en/.

The site has no tracking, server form storage, paid dependencies or external fonts. The contact form generates an email locally.

The dossiers and project screenshots are supplied by the author. Third-party products and trademarks are associated with their respective owners; no blanket asset license is applied.
