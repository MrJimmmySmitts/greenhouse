# Greenhouse: how it began

Before Greenhouse was a game of its own, it was designed and built inside
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), in that app's `docs/tavern-games.md`. These
are its sections from there, moved here unchanged on 2026-12-10 as the game's history.
Names and paths in them are the app's at the time. What the game is now is
[design.md](design.md).

## Garden Shed (built)

Now the **Greenhouse**, a game of its own in
[greenhouse](https://github.com/MrJimmmySmitts/greenhouse), with gardener levels and new
crops; the app imports it ([town-square.md](town-square.md), phase 5b). What follows is
how it was built here.

A shed that grows in real time, opened full size in place of the panels. Only frames and
placeholders, no art:

- **Layout** (the user's wireframe): seven stands in an arc (left, upper left, two at the
  top, upper right, right) and a wide **Supplies** bench along the bottom middle. Each
  stand shows its pot (a strip of soil once it's filled), a placeholder box for the plant
  that grows taller as it grows (a green "Ripe" box when it's ready), gauges for its water
  and the three nutrients, and its weeds and bugs as words. The middle says more about the
  stand last clicked and what's in hand.
- **Tending:** click a supply to pick it up, then click pots to use it (it stays in hand,
  so a row can be watered in turn); right-click puts it down. With empty hands a click
  looks at a pot, or harvests it once it's ripe. The supplies are seed packets (lettuce,
  carrot, tomato), fresh soil, water, N, P and K feed, pulling weeds and bug spray. Only
  seeds run out: two of each to start, and each harvest gives two back. Planting in an
  empty pot fills it with fresh soil first.
- **Crops:** lettuce ripens in 4 hours and eats mostly nitrogen, carrot in 6 (phosphorus),
  tomato in 8 (potassium). Fresh soil is full of all three; feed tops one up.
- **Health** is the worst of water, each nutrient and the pests, and sets how fast a plant
  grows; below 30% it stops. Water lasts about 5 hours. **Plants never die** (decided
  2026-12-04, keeping ground rule 2): a neglected plant just waits, and grows again once
  it's looked after.
- **Pests:** weeds come 3 to 8 hours after a pot is filled or weeded, bugs 5 to 12 hours
  after planting or spraying, then grow; past half they spread to the stands either side.
  Spray keeps bugs off for 6 hours. Their timing is drawn from the entries, so it's the
  same on every device.
- **The ledger:** every action is an entry (`plant`, `water`, `feed`, `weed`, `spray`,
  `harvest`, `soil`), and the shed is worked out from them and the clock
  (`games/shed/`), so it syncs. The service keeps the last shed and moves it on, only
  starting again for an entry synced in from before it; a pot that's settled (not growing
  and nothing changing) is skipped ahead, so a year away costs about a millisecond.
- The Taproom's card shows what's been harvested and what's growing.
