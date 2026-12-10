# Greenhouse: the design

A calm game of looking after plants over real time, played in short visits through the
day. It began as Number Go Up's Garden Shed and became a game of its own, which the app
imports.

How it began, inside Number Go Up, is in [origins.md](origins.md).

## The greenhouse

Seven stands in an arc, each with a pot, and a Supplies bench: seeds of each crop,
fresh soil, water, a feed for each of the three nutrients (N, P and K), weeding and bug
spray. Pick a supply up and use it on pots, one after another; with empty hands, look
at a pot, or harvest it when it's ripe.

Everything done is recorded, with its time and stand. The greenhouse is never stored:
it's worked out by playing the records through, letting real time pass between them.
So two devices with the same records see the same greenhouse, and it grows while
nobody's looking.

## A pot

A plant's **health** is the weakest of its water, its three nutrients, its weeds and
its bugs. It grows at full speed when healthy, slowing to a stop as health falls to
30%. A plant never dies: looked after again, it grows again at once, and a ripe one
waits as long as it takes to be harvested.

- **Water**: a full pot dries out in five hours while its plant grows.
- **Nutrients**: fresh soil is rich in all three. Each crop uses most of one as it
  grows, so a second crop in the same soil needs that one fed back (each feed adds
  half), or fresh soil.
- **Weeds** come up in any soil three to eight hours after it was last cleared, and
  **bugs** on a plant five to twelve hours after it was planted or sprayed (a spray
  keeps them off for six hours). Both grow until the pot is full of them, and a pot
  half full spreads them to the stands either side. When each comes is drawn from the
  record that started it, so every device agrees.
- **Seeds**: two of each crop to start, and two back from each harvest. Planting in an
  empty pot fills it with fresh soil first.

## Crops

| Crop | Hours to ripen | Uses most | Comes at gardener level |
| --- | --- | --- | --- |
| Lettuce | 4 | nitrogen | 1 |
| Carrot | 6 | phosphorus | 1 |
| Tomato | 8 | potassium | 1 |
| Bean | 5 | phosphorus (beans feed themselves nitrogen) | 2 |
| Pepper | 10 | potassium | 4 |
| Pumpkin | 12 | all three | 6 |

## The gardener

Each harvest teaches the gardener as much experience as the crop's hours to ripen, so
a pumpkin teaches three times a lettuce. Experience is worked out from what's been
harvested, so it needs no keeping of its own. Level 2 takes 20, level 3 40 more,
level 4 60 more, and so on, up to level 6, where everything is open.

Three stands are open at level 1, and each level after opens one more (all seven at
level 5). Levels are checked only when something new is done: a stand already in use
stays open whatever the level, and nothing done before is ever undone. That keeps the
past the same on every device, whatever level each was at.

In Number Go Up the character's level stands in for the gardener's: the app gives it
through its host, and its own records (in its synced ledger, under the key `shed`) are
played through the same rules.

## Choices made

These were picked as sensible defaults, and are easy to change:

- The level curve (`STEP` 20) and three stands to start (`FIRST_STANDS`).
- The three new crops, their hours, what they use and their levels.
- Supplies other than seeds are endless.
- The look: plain frames, gauges and words, with no art yet.
