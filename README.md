# IJeye timetable job

Runs every Monday on GitHub Actions (free) and publishes `ferry-timetable.json` on GitHub Pages.
The app checks that file at most once a day and uses it when it reaches further than the copy it shipped with.

Setup, once:
1. Create a public repository (for example `ijeye-data`) and upload everything in this folder, `.github` included.
2. Settings > Pages > Source: GitHub Actions.
3. Actions > Timetable > Run workflow, to publish the first file right away.
4. Put the address `https://<account>.github.io/ijeye-data/ferry-timetable.json` in the app's build setting `IJEYE_TIMETABLE_URL`.

When a run fails, GitHub mails the owner. Two kinds of failure:
- Timetable: the feed was missing or broken. The app keeps its last good file, nothing breaks yet.
- Live codes: GVB renumbered a line or pier. The app needs an update with the new codes.
