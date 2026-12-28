# Paper Day profile README: how it works

Repository: `giaBaoJS/giaBaoJS` (the profile repo). Everything GitHub shows is in `README.md` and `assets/`.

## Daily refresh (`.github/workflows/readme.yml`)

Twice a day (06:00 and 18:00, Ho Chi Minh City) the Action:

1. `tools/data3.py` fetches the live facts into `data/data.json`: the App Store version (iTunes lookup), the newest
   Foldy Toon and its cover (YouTube RSS of @peekafold), the contribution calendar and streak (GraphQL with
   `GITHUB_TOKEN`), the season (Christmas, Tết, Halloween, Mid-Autumn) and day or night. A source that is down keeps
   yesterday's value.
2. `tools/build5.py profile` redraws `README.md` and `assets/` with the hero in `PROFILE_HERO` (A balloons, B pop-up
   meadow, C banner sky, D paper street): the night plate after 18:00, the seasonal Foldy, the Now folding card, the
   Shipped strip and the streak Foldy (cheering on a 7+ day streak, yawning after 3 quiet days).
3. Commits only when something changed.

The hero is B (pop-up meadow), the default. The section header look is `HEADER_STYLE` (band, hills, tape, bunting; default band): add it to the "Draw the README" step's `env` to change it.

## Editing by hand

- "On my desk" lines: `NOW_DESK` in `tools/build5.py`.
- The games: `GAMES` in `tools/data3.py` (App Store ids) looks up which ones Apple already sells. A game in App Review
  shows "Coming soon" on its card and sits in the Now card's "In App Review" column; the day Apple sells it, its card,
  the Now card, the Shipped strip and the "apps live" number change by themselves (`NEW_GAMES`, `SENT_TO_REVIEW` in
  `tools/build5.py`).
- Shipped milestones: `SHIPPED` in `tools/build5.py` (the App Store update fills in by itself).
- Links, email, X handle: `LINKS`, `EMAIL`, `XHANDLE` at the top of `tools/build5.py`.

Run locally: `pip install pillow fonttools uharfbuzz numpy scipy`, then
`README_ROOT=$PWD python tools/data3.py && README_ROOT=$PWD PROFILE_HERO=B python tools/build5.py profile`.

Art: `gen3/` (hero plates, day and night), `sprites/` (Foldy poses, the duckling, seasonal Foldy, icons, Paper Paul),
`logos/` (Simple Icons, CC0), `fonts/` (Baloo 2, Nunito; OFL).

## Light, dark and phones

Every card is written four times: `x.svg` (light), `x-d.svg` (dark), `x-m.svg` (phone), `x-md.svg` (phone, dark).
The README picks one with `<picture><source media=...>`; GitHub keeps those media queries (checked with its Markdown API).
Dark mode always shows the night plate. Phones get their own portrait hero (`hero-phone-m.svg`) and full-width cards;
desktop-only pictures fall back to `thin.svg` on phones, phone-only ones to `dot.svg` on desktop.

## Frame animations

Foldy, the owl and the director are frame-by-frame animations (`frames()` in `tools/build5.py`): each frame is its own
picture, shown in turn by CSS keyframes, so GitHub plays them inside the SVG. The game frames come from Foldy Freeze
(`g_*`, `owl_*`); the seasonal and director frames were generated from them (`fr_*`).

## Hero (since 2026-12-28)

The hero is one cast poster (`HEROES["P"]`, `poster_hero()` in tools/build5.py): a paper sunburst plate
(`gen5/poster_day.jpg`, `gen5/poster_night.jpg` for the night run), the title drawn in SVG, and the team as separate
sprites (`sprites/team_<season>_<who>.png`, seasons none, christmas, tet, midautumn, halloween) so each one moves on
its own and the season dresses the whole team. It shows no game on purpose: a new game only adds a tile to `DOCK`
(an app icon under the hero, `sprites/app_<key>.png`). The old pop-up meadow is still `PROFILE_HERO=B`.
