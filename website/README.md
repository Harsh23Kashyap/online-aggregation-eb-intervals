# website

Vite and TypeScript site that shows the four measured cases from results/primary/results.json.

- `npm ci`, then `npm run build` (projects data into public/data.json, writes dist/).
- `npm run check` recomputes the projection from results.json.
- `npm run preview` serves dist/ on 127.0.0.1.
- SITE_BASE sets the base path (default "./").
- build/ projects and checks the data; tools/check_export.py checks an exported case note.
