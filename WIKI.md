# Blackridge Wiki

First written 22 Nov 2026 · @Darko · statuses checked against the code in this repository on 3 Dec 2026. The surface layer (hunger at home, the world outside, the Order's grain, relics that tell the story) was added on 4 Dec 2026 from that day's session.

## Overview

Blackridge is a mining game where the round ends when the next Bitcoin block is found, and nobody knows when that will be. You go down, fill your bag, and try to be out before the bell. Whatever you carry out rebuilds a ruined town, and everything you build lets you dare a little deeper next time.

A player's day has three parts:

1. **The shift.** A run into the mine that lasts minutes. Tense, short, playable with one thumb.
2. **The town.** Spend what you brought up on buildings, gear and repairs.
3. **The household.** Feed the family, answer the Order, pick tomorrow's contract.

What makes it different from other mining and building games:

- The timer is real. The bell is a Bitcoin block, so not even the makers can predict or rig it.
- The risk is always shown as an honest percentage. There is never a countdown.
- You build inside the mine as well as above it, and what you build is your way out.
- The lost are remembered. Names stay on the wall for good.

### Status marks

| Mark | Meaning |
|---|---|
| **Built** | In the code today. The build that has it is named. |
| **Partly built** | Some of it is in the code; what is missing is listed. |
| **Decided** | Agreed in our sessions, not in the code yet. |
| **Proposed** | A suggestion, yours to change. Not in the code. |

## What is built today

The repository holds four playable builds. They share the block clock and the bell, but not the same rules, so each status below names its build. Everything is points only: no accounts, no wallet, no real money.

| Build | Address | What it is |
|---|---|---|
| **3D** | `/3d/` | The newest and fullest: 15 levels, the Order's stall, the Great Vault, the weight bag, a shared-shaft server |
| **Cutaway** | `/` | The 2D painted mine this wiki was first written about: 12 levels, four zones, Bitcoin ore, a ten-slot bag |
| **Rope** | `/rope/` | The first version: one rope, hold to go down |
| **One Bell** | `/onebell/` | A mini-game: one endless ladder, and the only build with a town |

The six stages of the build order, at a glance:

| Stage | Status |
|---|---|
| 1. The shift | **Built** (all four builds). Not yet judged on real blocks. |
| 2. The town | **Partly built**: a village in One Bell, with a different building list |
| 3. Building the mine | Proposed, nothing built |
| 4. The household | Proposed, nothing built |
| 5. The Order | **Partly built**: the stall and the Great Vault (3D). No decrees, seasons or Engine House. |
| 6. Crews and other miners | **Partly built**: a shared shaft where miners see each other (3D server, run locally only). No robbery, crews or wall. |

Where the 3D build differs from the design in this wiki:

| Topic | This wiki's design | 3D build today |
|---|---|---|
| Levels | 12 in four zones | 15: five tiers and the Vault at the bottom |
| Bag | 10 slots | 40 units of weight |
| The paying ore | Bitcoin ore; amber is a cheap mineral | Amber pays; coal, iron and silver pay nothing |
| Oil | The lamp dies when it runs out | A lamp lasts the whole block; oil only widens the light |
| The relic | One per mine, below level 9, collected | The Vault piece on level 15, worth a tenth of the Vault |
| Split of 100 spent | 70 mine / 15 buy-back / 10 house / 5 Vault | 89.7 pot / 10 the Order's counter / 0.3 Vault, and 10% of what is carried out to the studio |

The cutaway build still follows the wiki's design on levels, bag and Bitcoin ore.

## The Shift

The shift is the core of the game: one trip down and back, with the bell hanging over it. **Status: Built** in all four builds.

- **The hatch.** It opens when a block lands. Everyone uses the same shaft. *Built.*
- **The bell.** When the next block lands the bell rings once. Anyone still below is caught at that instant. There is no warning and no second sound. *Built.*
- **The clock.** The screen shows how long the current block has been open and how long the previous one lasted. It counts up, never down. *Built.*
- **The honest percentage.** One number, always visible: the chance a block lands before you reach the hatch if you leave now and make no mistakes: `1 − e^(−seconds / 600)`. *Built.*
- **Oil.** *Built, two different ways.* Cutaway: a tank that burns below the hatch, about ten minutes when full. 3D: one lamp lasts until the next block however many trips you make; each measure of oil (up to four) widens the light by about a quarter and burns down in about 150 seconds below.
- **The bag.** *Built, two different ways.* Cutaway: ten slots, a full bag halves your speed. 3D: 40 units of weight (Vault piece 10, amber 4, silver 3, iron 2, coal 1); weight slows the climb only, so a full bag takes twice as long per level.
- **Controls.** Walk directly, E at a ladder to climb and E at a deposit to dig, then drag along the crack to swing: 2 clean swings, up to 5 sloppy ones. Click or tap where to go on the 3D build. *Built.*
- **Fog.** You see only what your lamp reaches; the ore that pays glimmers faintly through the dark. *Built.*
- **Falls.** Gaps and rubble need a jump. A fall stuns for 3 seconds and spills a quarter of the bag. Falls never kill. *Built (cutaway, 3D).*
- **If the live feed drops**, the game pauses and a block missed during the outage never catches you; in 3D you are brought up and the bag goes back to the mine. *Built.*

What being caught costs:

| Version | You lose | Status |
|---|---|---|
| Today's builds (points) | The bag and the lamp | Built |
| Sats version | Everything in the bag, the lamp, and what the shift cost you. Permanent. | Decided |
| Play Store version | The bag. Gear is damaged, not destroyed. | Proposed |

## The Mine

Each zone looks, sounds and pays differently. **Status: levels and zones Built; sound by depth Partly built.**

The design, as built in the cutaway (12 levels, four zones):

| Zone | Levels | What you find | What you hear |
|---|---|---|---|
| The Workings | 1 to 3 | Amber and iron, almost no Bitcoin ore | Timber creaking, the winch chain above you |
| The Wet Levels | 4 to 6 | More Bitcoin ore, the first dead lamps and split bags | Water dripping with a long echo; the chain is gone |
| The Crystal Galleries | 7 to 9 | Silver appears, Bitcoin ore is common | A thin ringing from the crystals |
| The Deep | 10 to 12 | The richest ore and the one relic | The hum, low and slow like a heartbeat |

The 3D build has 15 levels:

| Tier | Levels | Materials | Amber pieces per level | Gaps and rubble per level |
|---|---|---|---|---|
| 1 | 1 to 3 | coal | 6 | 0 |
| 2 | 4 to 6 | coal, iron | 4 | 0 to 1 |
| 3 | 7 to 9 | iron | 3 | 1 |
| 4 | 10 to 12 | iron, silver | 2 | 1 to 2 |
| 5 | 13 to 14 | silver | 1 | 1 to 2 |
| The Vault | 15 | none | the Vault piece | 0 to 1 |

- **Time.** 10 seconds a level going down; `10 × (1 + weight/40)` seconds a level coming up. *Built (3D).*
- **The mine grows with the crowd.** Two side tunnels a level, and one more for every ten miners below. *Built (3D).*
- **Shallow ore regrows.** Levels 1 to 6, about every 30 seconds, from a quarter of the block's amber. *Built (3D).*
- **The layout changes every block.** Each mine is laid out from the block's hash. On the shared-shaft server it also uses a secret value: the server publishes a hash of the seed first and reveals the seed after the block, so nobody can map it ahead of time and anyone can check it afterwards. *Built (3D server).* In the single-player builds the layout comes from the public hash alone, so it can be read ahead.
- **Music by depth.** One track per depth band, crossfaded as you go down. *Built (3D, One Bell).*
- **Ambience by depth** (the chain, the drip, the crystal ringing). *Decided, not built.*
- **The hum.** Written into the 3D build and switched off; the server already sends its strength, louder nearer the Vault. *Partly built.*
- **The chain tells you how far you are.** *Decided, not built.*
- **Fear comes from quiet:** a low drone, rare far-off sounds, breathing and heartbeat. *Decided, not built.*
- **After the bell, silence.** In One Bell the bell stops the music so it is heard alone. *Built (One Bell).* Not checked in the other builds.

## Deposits

Each deposit must be recognisable at a glance. **Status: Built, with a different list in each build; the relic is not built.**

The design, as built in the cutaway:

| Deposit | Look | Where | What it is for | Status |
|---|---|---|---|---|
| Bitcoin ore | Black rock with molten orange-gold running through it; pulses slowly | Rare on levels 1 to 3, richer with depth | The only deposit that counts as sats (points on Play) | Built (cutaway): 1 / 3 / 8 / 20 a node by zone, a rare rich node 5 times that |
| Amber | Pale glowing crystal | Every level | Common mineral, low value, used for lamps and contracts | Built as a counted mineral; no use yet |
| Iron | Dark, heavy, no glow | Every level | Twice the weight; picks, rails and repairs | Built as a counted mineral; no use yet |
| Silver | Bright cold blue-white | Levels 7 to 12 | Rare, high value; fine gear and Order tithes | Built as a counted mineral; no use yet |
| Relic | One per mine | Below level 9 | Collected in the Reliquary; never spent | Decided, not built |

In the 3D build the names moved:

| Deposit | What it is | Status |
|---|---|---|
| Amber | The ore that pays, drawn with the Bitcoin ore model. Worth 20 : 29 : 59 : 149 : 159 by tier, scaled to the block's budget; pieces vary around that. | Built |
| Coal, iron, silver | Weigh 1, 2 and 3. Banked and counted in the record; worth no points and used for nothing yet. | Built |
| The rich level-1 node | One block in ten: worth about ten lamps, never more than a quarter of the block's amber. | Built |
| The Vault piece | One per block on level 15. See the Order of the Bell. | Built |

One Bell has its own five: copper, ember, moonstone, blackglass and bell gold.

The ore that pays is the only thing that shows through the fog. Every light you see in the dark is money, and that is what pulls people deeper. *Built: from level 7 down in the cutaway, a faint glimmer in 3D.*

## Gear

A miner carries three things, and all three wear out. **Status: buying a kit, lamps and oil is Built (3D); wear and repair Decided; tiers Proposed.**

| Item | What it does | How it improves | Status |
|---|---|---|---|
| Pick | Sets how many strikes a deposit takes | Iron head, then silver-edged: fewer strikes | One pick, in the kit. Deeper ore already takes more swings (1 to 2.5 times). No tiers. |
| Lamp | Sets how far you see and how fast oil burns | Bigger tank, wider light, slower burn | One lamp. Oil widens the light (3D). No tiers. |
| Bag | Sets how many slots you have and how much weight slows you | More slots, better straps | One bag. No tiers. |

- **Gear wears out.** Each item lasts a set number of shifts and is then repaired or replaced with iron, amber and silver. *Decided, not built.*
- **The Order always sells.** A new miner can always buy a basic kit at the Order's store. *Built (3D): the Order's stall.*
- **Nothing sells for more than it cost.** Used gear sells back for a fraction. *Decided, not built: nothing can be sold yet.*
- **On the miner's body.** Pick, lamp and bag are drawn as separate pieces, so the bag hangs flat when empty and swells as it fills. *Built (3D): empty, half and full bag models, a belt lamp, a pick.*
- **Skins (Play version).** Helmets, coats and lamp styles change the look only, never the odds. *Proposed.*

## The Town

Blackridge starts as a ruin, and every building you raise unlocks something in the mine. This is the long game that brings players back for months. **Status: Partly built. One Bell has a working village with a different building list; the list below is Proposed and not built. The tavern, the Order and the wall of names are Decided.**

What One Bell's village has today (points only, kept in the browser):

| Built in One Bell | What it does |
|---|---|
| Nine plots and the hatch | Tap an empty plot to build |
| Smelter, Lamp works, Jeweller, Glassworks | Turn ore into copper bars, lamps, jewels and panes, on timers that run while the game is closed |
| Cottages, up to four | Each adds one order |
| Orders | Ask for 1 to 4 of one good and pay coins |
| Bell tower | Seven stages; when complete, your own bell rings over the village at every block |

The town as proposed for Blackridge:

| Building | What it unlocks | Built with | Status |
|---|---|---|---|
| Your house | Rooms for the family, storage, a bed that restores stamina | Timber, iron | Proposed (One Bell has cottages) |
| Winch house | The hatch itself; upgrades make the first ladder faster | Iron | Proposed |
| Forge | Better picks, repairs at half the price | Iron, amber | Proposed (One Bell has a smelter) |
| Lamp works | Bigger oil tanks, fixed lanterns for the mine | Amber, silver | Proposed (One Bell's makes lamps as goods) |
| Timber yard | Supports, ladders and rails for building below | Iron | Proposed |
| Assay office | Better prices for minerals; shows what a level is likely to hold | Silver | Proposed |
| Tavern | Contracts, patrons, hired hands, rumours | Timber, amber | Decided |
| Chapel of the Order | Decrees, the tithe, the Great Vault | Silver | Decided (the Vault itself is built in 3D) |
| Reliquary | Displays relics; full sets give permanent bonuses | Relics | Proposed |
| Graveyard and wall | Names of the lost; visiting it gives a small blessing | Nothing: it fills by itself | Decided |

- **Each building has levels.** Level 1 is cheap and quick; later levels need silver and relics from the deep, so the town pulls you down. *Proposed. Built only for One Bell's bell tower.*
- **The town shows your history.** Lit windows, smoke from the forge and new roofs make progress visible at a glance. *Built in One Bell (smoke and fires while workshops work).* The 3D build has a painted town behind the headframe, as scenery only.
- **No pay-to-skip on danger.** Buildings may be hurried in the Play version, but nothing bought changes the bell or the percentage. *Decided.*

## Building the Mine

You build inside the mine as well as above it, and everything you build shortens your way out. This is the part no other mining game has. **Status: Proposed. Nothing built.**

| What you build | What it does | The catch |
|---|---|---|
| Timber supports | Open a collapsed tunnel for good | Cost iron and time spent below |
| Fixed lanterns | Light a stretch of tunnel without burning your oil | Need amber to stay lit |
| Cart rails | Carry your bag to the shaft so you climb unloaded | The cart is slow and can be robbed |
| Ladders and shortcuts | Join two levels directly | Other miners can use them too |
| The lift | Raises you several levels in seconds | Runs only while the winch house is staffed |

- **Building takes shift time.** Hammering a support in place uses minutes you could have spent digging, with the bell still hanging over you.
- **What you build stays.** The tunnels change every block, but your works stand in the fixed parts of the shaft and the main galleries.
- **Building is how you go deeper.** A new player can reach level 3 and back. The deepest levels are only sane with rails, lanterns and a lift behind you.
- **Open question.** In the shared sats mine, works should belong to everyone or to crews. In the Play version each player can have a mine of their own.

## The Household

Every miner has a family at the surface, and they are the reason he goes down. This is the layer that gives the mine its weight. **Status: the debt clause is Decided; family needs and jobs are Proposed. Nothing built.**

- **The family.** A few named people in your house. They need food and warmth, and their state shows when you come home.
- **Jobs.** Family members can work in the town: at the forge, the tavern or the timber yard. Each job brings a small steady income.
- **The second miner.** A grown child can be trained and sent down in your place. If he is caught, he is gone.
- **Choices that stay.** What you did below, such as sharing oil or robbing a man, is known at home and changes how the house greets you.

### Hunger at home

The house is never calm. The Hunger sits at your table too. **Status: Decided in outline on 4 Dec 2026; the pantry is Proposed. Nothing built.**

- **Always pressure.** The family has to eat, and that need never stops. *Decided.*
- **Life goes on while you are away.** The family eats once a day whether you open the game or not. *Decided.*
- **The pantry.** Food is bought ahead and stored, so a miner stocks up before he leaves. This gives a reason to carry out more than today needs. *Proposed.*
- **Where the food comes from.** It is bought from the Order (see The Order of the Bell). The money flows back into the game the way lamp money does. *Decided.*
- **One rule to keep the two halves apart.** The mine is the only place money comes from, and the house is the only place it goes. *Proposed.* This clashes with two older ideas on this page: family jobs that bring a steady income, and engines that earn above ground. One of the three has to give.

Not decided:

- What happens when the pantry is empty: someone is lost for good, or the Order takes them against a debt.
- Whether a family may keep a small plot that stretches the pantry but can never feed them.
- The price of food in satoshis. A first figure to tune from, not tested: one day's food for the family costs about what one lamp costs. Anything higher has to be checked against the simulator's finding that a typical miner already gets back 70 to 87% of what he spends.
- With real money, a loss that keeps ticking while the player is away is one more thing for the lawyer.

The debt clause, as agreed:

- A miner who signs a patron's contract and is caught below level 1 leaves a debt to that patron.
- The debt is fixed at signing and written plainly in the contract. Nothing is hidden.
- The household works it off in the patron's service, in about one season.
- Anyone may pay it on the family's behalf.
- A patron can never sign his own contract.

This clause is what makes the story dark, and it will raise the age rating on the Play Store.

## The Order of the Bell

The Order runs Blackridge: it rings the bell, sells the gear, buys the minerals and keeps the Great Vault. **Status: the stall and the Great Vault are Built (3D); the creed is Decided; buying minerals, decrees and the ledger are not built.**

- **The creed.** The mine is alive because it is fed, and it is fed by greed. The Order does not hide this. *Decided.*
- **What the Order wants.** A full Vault, because the Vault keeps it in power. *Decided.*
- **The grain.** The Order owns the one stretch of good land left, the green ring around Blackridge, and sells the grain from it. This is how it really stays in power. *Decided, 4 Dec 2026. Not built.*
- **Why nobody rises against it.** Everyone believes only the Order knows how to keep the Hunger below, and nobody dares test it. And every miner still hopes tomorrow is his big run. *Proposed.*
- **The old uprising.** The town rose once. The mine went unfed for a few days, and the green ring shrank by a field that never came back. Nobody has tried since. Told through a relic. *Proposed.*
- **The store.** *Built (3D) as the Order's stall:*

  | Item | Price in points |
  |---|---|
  | Starting kit: 3 lamps, pick, bag | 1,000 |
  | A lamp | 300 |
  | A measure of oil | 50 |

  A new player starts with 2,000 points. The Order does not buy minerals yet: *Decided, not built.*
- **The Great Vault.** *Built (3D).* It stands painted on the cliff above the town and fills in front of everyone, with porters carrying ore up to its gate. It is fed by a small share of every purchase, a share of every bag the bell catches, and half of every dropped piece of amber. One **Vault piece** lies on level 15 each block: it weighs 10 and is worth a tenth of the Vault if carried out. Dropped or caught, it goes back.
- **The season's prize.** What the Vault pays at the end of a season, to whom and when. *Undecided.*
- **Decrees.** Each week the Order changes one rule: iron pays double, the lower levels are sealed, lamps burn faster. *Proposed, not built.*
- **The ledger.** The Order records everything: who came up, who did not, who robbed whom. *Decided, not built.* Today each player has a private record in the browser.

How the money moves in the 3D build today:

| Event | Where it goes |
|---|---|
| A kit, a lamp or oil is bought | 89.7% the mine's pot · 10% the Order's counter · 0.3% the Great Vault |
| Amber is carried past the hatch | 90% the miner · 10% the studio ("the Order takes a tenth") |
| The bell catches a bag | 87.6% back to the pot · 10% the studio · 2.4% the Great Vault |
| Dropped amber is picked up by someone else | Half to the picker · half to the Great Vault |

The pot is seeded with 100,000 points and each block places 4% of it in the mine as amber. The mine pays out a share of what players spent and never promises a fixed amount, so the house cannot lose: the simulator ran 100,000 shifts per strategy and the pot never paid out more than came in. The split is shown in the stall. The design's split (70 / 15 / 10 / 5) is in Economy and tokenomics below.

## The Engine House

The Engine House is a full Bitcoin mining operation, told in Blackridge's own terms: you buy machines, fuel them, cool them, and they earn a share of a purse every time the bell rings. **Status: Proposed. Nothing built.** (Coal is already a deposit in the 3D build, with no use yet.)

Nobody rings the bell, but machines can listen for it. A listening engine is a brass and iron machine that strains to hear the hum. When the bell rings, the Order pays a purse, split among all engines in town by how hard each was listening.

| Real Bitcoin mining | In Blackridge |
|---|---|
| Mining hardware (ASIC) | Listening engines, sold by the Order in marks I to IV |
| Hash rate | Draw: how hard an engine listens |
| Electricity | Coal, dug in the mine, and lamp oil |
| Heat and cooling | Engines overheat; water is piped from the Wet Levels |
| Block reward | The purse paid at every bell |
| Difficulty | The more engines in town, the smaller each one's share |
| Mining pool | A crew's shared engine house |
| Halving | The purse shrinks at set points in the season |
| New hardware generations | Each new mark makes older engines earn less; engines also wear out |
| Running at a loss | When coal costs more than your share pays, you shut engines down |

What the player does:

- **Buy.** Engines cost points (sats in the sats version) plus iron and silver.
- **Fuel.** Engines burn coal every block. No coal, no share. Coal comes from your own shifts, from contracts, or from the Order's store.
- **Cool.** More engines need pipes, pumps and a bigger house, or they break down.
- **Upgrade and scrap.** New marks arrive each season. Old engines can be sold for scrap iron.
- **Decide.** Each day you weigh the coal price against the purse, as a real miner weighs power against reward.

Why it belongs in this game:

- It splits the town in two. Engine owners are paid when the bell rings. Miners below are caught when it rings. The same sound is one man's wage and another man's end.
- It gives patrons a business. They own engines and pay miners to fetch coal, which is why they write contracts.
- It earns while you are away. Engines keep listening when the game is closed, which is the strongest reason to come back and collect.
- It teaches real mining. Players learn difficulty, halving, pools and running costs without a single lecture.

Guardrails:

- Engines never change when the bell rings or the honest percentage.
- One player's share is capped, so the richest cannot take the whole purse.
- The purse is a fixed slice of what players spent, never a promised return.
- Open legal question for the sats version: selling machines that pay a yield can look like an investment scheme. This needs the lawyer before any sats are involved. In the Play version it is points only.

## The Tavern

The tavern is the marketplace, where rich players and poor players need each other. **Status: patrons, runners and contracts are Decided; crews are Proposed. Nothing built.** The nearest thing in the code is One Bell's orders, which ask for goods and pay coins.

- **Patrons.** Players with money who need rare materials, relics and treasure. They finance expeditions and never go down themselves.
- **Miners.** Players who take a contract because it pays for oil and gear they could not afford.
- **Runners.** Go-betweens who match patrons with miners and take a cut.
- **Contracts.** Each one names what to bring up, from which level, what it pays, and the debt if the miner is caught. Every term is shown before signing.
- **Daily contracts.** The Order posts a few small jobs each day for players with no patron.
- **Hired hands.** Once your tavern is built, you can send a hired miner down while you are away. He brings back less than you would, and he can be caught too.
- **Crews.** A group of players who pool materials to raise the big works: a deeper lift, a second shaft, a chapel bell of their own.

## Other Miners

You are never alone in the mine, and every meeting is a decision. **Status: the shared shaft is Built (3D server, run locally only, not hosted); robbery, writs and the brand are Decided; meetings and the wall are Proposed.**

- **One shaft for all.** Rich and poor use the same hatch, so the poorest player always has hope. *Built (3D server): the server decides every move, node, bag and payout. A load test with 200 miners passed.*
- **Seeing each other.** The twelve nearest miners are drawn in full with their names; those further off show as lanterns moving in the dark. *Built (3D, online).* In practice mode the Vault is fed by 100 simulated miners.
- **Dropping ore.** A miner can drop ore for another to pick up. Dropped amber is worth half to the picker; the other half goes to the Vault, which stops relays. *Built (3D).*
- **A man with a dead lamp.** Share your oil, walk past, or take his bag. Each choice costs or pays something, and each is remembered. *Proposed, not built.*
- **Robbery.** A miner can cut a bag, cut a rope or douse a lamp. Nobody kills directly; the bell does that. *Decided, not built.*
- **Writs and guards.** A robbed miner can buy a writ against the thief, and the Order's guards act on it at the hatch. *Decided, not built.*
- **The brand.** A thief is marked in the ledger for everyone to see. *Decided, not built.*
- **The wall of names.** Everyone caught is carved on it, with the block number and the level they reached. It never resets. *Decided, not built.*
- **No bots.** Digging takes physical strikes at a deposit you have to walk to. *Partly built: the swing is in, but a script can still send it. Checking the timing and shape of each stroke on the server is listed in `3d/CRACKS.md` and not done.* The simulator's answer holds meanwhile: no strategy returns more than it costs.
- **No accounts yet.** A player is a random token kept in the browser. *Not built: sign-in, recovery.*

## Seasons and Reasons to Return

A player should have a reason to open the game every day, every week and every season. **Status: the founders' season is Decided; the rest is Proposed. Only the per-block mine is built.**

| When | What happens | Status |
|---|---|---|
| Every block | A new mine layout and a fresh chance; the main event runs on the real Bitcoin clock | Built |
| Any time | A quick mine with a hidden timer of 2 to 4 minutes, for short sessions (Play version) | Proposed. Test mode (`?test`, blocks about a minute apart) exists for testing only. |
| Daily | Three small contracts from the Order; the family needs feeding | Proposed. One Bell counts a streak of days with a banked run. |
| Weekly | A new decree changes one rule; crews race to finish a town work | Proposed |
| Each season | The Great Vault opens for the season's best; a new chapter of the story; a new relic set | Proposed. The Vault exists; seasons do not. |

- **Founders' season.** About a month, 500 players, points only. Founders keep a mark on the wall for good. *Decided.*
- **Leaderboards.** Deepest level reached, richest single shift, longest run of safe returns. *Not built: each player has a private record (shifts, deepest level, times caught, spent, kept, net, best shift, Vault pieces).*
- **Relic sets.** One relic per mine means sets take weeks to finish, and a full set changes how your town looks. *Proposed.*
- **Rare blocks.** A block that takes an hour is an event in itself: the whole server is below, getting greedier by the minute. *Happens by itself once there is a crowd.*

## Two Versions

The same mine ships in two forms, because sats cannot come out of a Play Store game. **Status: Decided in outline. Neither is released: every build today is a web page playing for points.** I am not a lawyer; the Play rules below are as I read Google's policy on 22 November 2026 and need checking before launch.

| | Play Store version | Sats version |
|---|---|---|
| Where | Google Play | Your own website |
| Ore | Points with no cash value; nothing can be withdrawn | Real sats over Lightning |
| Cost of a shift | Free, with oil that refills over time | About 330 sats for a shallow shift, 1,000 or more for the deep |
| Being caught | Lose the bag; gear is damaged | Lose everything carried. Permanent |
| How it earns | Oil packs, skins, a season pass, optional ads for a free refill | 10% house share of everything spent |
| Needs | A Play developer account and an age rating | A lawyer and a gambling licence in Croatia first |

- **Why two.** Paying for a chance at something with real-world value counts as gambling on Google Play unless the app has Google's gambling approval, and potential earnings cannot be used as a selling point.
- **What stays the same.** The real block clock, the bell, the honest percentage, the town, the story. The block timer is only public data.
- **Adjusted for the Play public.** Portrait screen, one thumb, big buttons, a guided first shift, and the quick mine for short sessions. *Partly built: tap where to go and a compact bar on phones (3D). The guided first shift and the quick mine are not built, and the 3D build still asks for the phone to be turned sideways.*
- **Fair play.** Nothing sold in either version changes the bell or the odds.
- **Order of release.** Play version first, to learn whether the game is fun and what players do. The sats version follows only after legal advice.

## Lore

Blackridge is a poor mountain town built over a mine that hums, and the people who run it know exactly what it is. **Status: Decided in outline.** The full lore we typed out earlier should be pasted in here.

- **The hum.** The Deep was first heard as a humming under the earth. It is loudest on the lowest levels, slow like a heartbeat.
- **The mine is alive.** It lives because it is fed, and it is fed by greed. It gives ore to draw men down and keeps the ones who stay too long.
- **The bell.** Nobody rings it. It rings when the mine has had enough, and no one has ever predicted it.
- **The Order of the Bell.** They keep the hatch, the ledger and the Vault. They do not lie about the mine; they simply profit from it, and they mean to stay in power.
- **The patrons.** Rich families who never go below. They want relics and rare ore, and they pay the poor to fetch them.
- **The miners.** Villagers who go down to feed their families, and whose families answer for them if they do not come back.
- **The tone.** A dark fairy tale: plain, sinister, never gory. The horror is in the contract and the silence after the bell.

### The world outside

Why the whole world comes to this one town. **Status: Decided, 4 Dec 2026.**

- Outside, the Long Hunger never stopped. Fields are dead in every direction and nothing planted comes up.
- Around Blackridge alone a ring of land still grows.
- People walk for weeks toward the only green left. Nobody leaves, because there is nowhere to go back to.
- The Order owns that ring and sells its grain.

### What is at the bottom (spoiler)

This is the reward for reaching the deepest levels, so it must never appear in the opening story, the store page or anything a new player sees. This wiki sits in a public repository, so anyone who looks can read it here.

- **The Hunger went underground.** The Long Hunger did not end; it went below. The mine is the Hunger, and the ring stays green because it is kept fed down there. *Decided: Darko liked this on 4 Dec 2026.*
- **What amber is.** Not ore, but what the mine makes of what it keeps. *Proposed.*
- **The Vault.** Where everything the mine keeps is gathered. The Order guards it because an empty Vault would let the Hunger come back up. *Proposed.*
- **Set aside:** the Order as men who only pretend to know what is going on, and use the fear to stay in charge. Raised on 4 Dec 2026 and left out for now.

### Relics tell the story

**Status: the wish for many more relics and the rule that they cannot be sold are Decided (4 Dec 2026); how they are told is Proposed. Nothing built.**

- **Many more relics.** The lore is found in pieces, in the mine, and there should be far more of them than this page planned. *Decided.* This replaces "one relic per mine", which now needs a new number.
- **A relic has weight and no price.** Carrying one means leaving amber behind. It adds no money to the game. *Proposed.*
- **The finder is the storyteller.** Whoever carries a relic out reads its whole passage. The town sees only its title, his name and the block it came from. He may tell it in the tavern, which opens it to everyone, or keep it. *Proposed.* Whether telling is his choice or automatic is not decided.
- **The rarest lie deepest.** Players will post what they find, which costs nothing and spreads the game, so the deepest passages should be very rare. *Proposed.*
- **Relics cannot be sold.** *Decided for now.* Selling them as collectibles was considered and set aside: a story stops being secret after the first screenshot, a relic with a price gives bots a reason to farm the deep, and it adds a legal question. What could one day be worth something is being first: the one original, marked with the finder's name and block.

### The opening story

The story a new player reads first, as a book of eight pages that turn: one poor family, one winter, the father going down the hatch, told by his child. It stops before anything in "What is at the bottom". *Built, in the folder `trailer/`, waiting in a pull request and not yet on the main branch.*

In the builds today the game is still titled Blockmine; the name Blackridge does not appear on screen yet.

## Build Order

The game is built in six stages, and each stage must be fun before the next begins.

1. **The shift.** Make one trip down and back worth repeating.
2. **The town.** One town screen with five buildings: house, forge, lamp works, timber yard, tavern.
3. **Building the mine.** Supports, fixed lanterns and rails.
4. **The household.** Family, needs, jobs.
5. **The Order.** Decrees, the Vault, seasons, and the Engine House.
6. **Crews and other miners.** Shared works, meetings, robbery.

Where stage 1 stands today:

- [x] Live Bitcoin block clock, counting up, with the previous block's time
- [x] Honest percentage on screen
- [x] Twelve levels in a cutaway view with fog (cutaway); fifteen in 3D
- [x] Direct controls with ladder and pick prompts; tap where to go (3D)
- [x] Art for tunnels, surface, hatch, props and four deposits
- [x] Bitcoin ore, iron and silver added to the mine (cutaway); amber, coal, iron and silver (3D)
- [x] Bag that shows empty when it is empty (3D)
- [x] Animated miner from the 3D model: walk, climb, swing, jump (3D; sprite sheets in One Bell)
- [x] Depth layers and real lamp light (3D)
- [ ] The miner's stumble: the model has no such animation
- [ ] One screen filter: the 3D build has tone mapping only
- [ ] Recorded sounds. One Bell has a recorded bell, pick and falling stone, and there is music by depth; the cutaway and 3D still make the bell and knock in code, and there is no cave ambience
- [ ] Ten shifts played on real blocks to judge whether it is fun: nothing in the repository records this

Done beyond the stage 1 list (3D build):

- [x] The Order's stall, the pot and the Great Vault with its piece
- [x] A strategy simulator: 100,000 shifts per strategy, all checks pass (`sim3d/`)
- [x] A cheat hunt with fourteen cracks tried (`3d/CRACKS.md`)
- [x] The shared-shaft server and a load test (`server3d/`)

Started from later stages:

- [x] Stage 2: a village with workshops, cottages, orders and a bell tower, in One Bell only
- [ ] Stage 2: a town joined to the main mine
- [ ] Hosting for the shared shaft, accounts, leaderboards

Names marked Proposed in this wiki, including the four zone names and the town buildings, are suggestions and are yours to change.

## Market research: Google Play

No game found on Google Play combines a mine, a timer nobody can predict, and the real odds shown on screen. The closest games each do one part. Checked 23 November 2026 from search listings; revenue figures are third-party estimates, and the pages were not opened in full.

### Similar games

| Game | What it is | What the listing reports | Lesson for Blackridge |
|---|---|---|---|
| Idle Miner Tycoon | Bright cartoon mine management, earns while you are away | 180 million installs, 4.5 stars; about $300,000 a month by Sensor Tower's estimate | The mining theme has very wide reach. There is no risk in it at all, which is our opening. |
| Deep Rock Galactic: Survivor | Dark mining auto-shooter with extraction at the end of each run | Google Play Best of 2026, Best Indie; free to try, $9.99 to unlock | A darker indie mining game can win on Play. Free to try, then one purchase, is an accepted model. |
| Arena Breakout | Extraction shooter: carry loot out or lose it | 80 million registered users reported in 2023 | "Your loot or your life" works on phones. Every large example is a shooter. |
| Grim Soul | Dark fantasy survival: collect resources, build a fortress | Listed as a dark fantasy online survival RPG | A dark look sits well beside a collect-and-build loop like our town. |
| Limbo | Monochrome, wordless platformer | Praised for sound: breathing, footsteps, breaking glass | Atmosphere on a phone comes from silhouette and sound, not detail. |
| MISFITZ (upcoming) | Extraction for casual players | Its studio pitches five-minute sessions | Others see the same gap: short extraction sessions for phones. |

### What the market numbers say

| Measure | Figure | Source |
|---|---|---|
| Where mobile game income comes from | 60–70% in-app purchases, 20–30% ads, 5–15% subscriptions and battle passes | MWM |
| Best-performing model | In-app purchases plus rewarded video plus a battle pass | Galaxy4Games |
| Players who return the next day (median) | About 22% | GameAnalytics 2026, via ASOHot |
| Players who return after 7 days (median) | Just under 4% | Same |
| Players who return after 30 days (median) | 0.7–0.8% | Same |
| Top quarter of Android games, next day | 25–27% | GameAnalytics, via Game Growth Advisor |

### Google's rules that shape us

- An app without gambling approval cannot accept money for a chance to win assets of unknown real-world value.
- Developers may not promote or glamorize earnings from playing or trading.
- Mining cryptocurrency on the phone itself is not allowed. Our Engine House is fiction inside the game, so it must never use the phone's processor to mine.

This is a reading of the rules, not legal advice.

### What this means for Blackridge

1. Lead with the bell and the honest percentage. Nobody else has them.
2. Keep a session to a few minutes. The Play version's quick mine fits what the market is moving toward.
3. Give players something earned while away. The Engine House does the job Idle Miner Tycoon's offline income does.
4. Judge the first test by next-day return. Above 25% on Android would put it in the top quarter.
5. Keep the Play version on points only. The sats version stays on our own site after legal advice.

## Economy and tokenomics

The mine never pays out a fixed amount: it pays back a share of what players spent. The design: out of every 100 spent, 70 return to the mine as Bitcoin ore, 15 buy back minerals, 10 go to the house and 5 to the Great Vault. The 10 and the 5 are decided; the 70 and the 15 are proposed.

**What is built differs.** The 3D build uses the split in The Order of the Bell above: 89.7 to the pot, 10 to the Order's counter, 0.3 to the Vault, and a further tenth of whatever is carried out. There is no mineral buy-back. The simulator moved the Vault's share down from 5 because a lone Vault runner in a full mine came out ahead. Which split is the real one is an open question below.

### Two versions, one game

| | Play Store version | Sats version |
|---|---|---|
| Where | Google Play | Our own site, only after legal advice |
| Currency | Points with no cash value | Sats over Lightning, on an internal ledger |
| Withdrawal | None | Yes |
| Income | Oil packs, skins, a season pass, optional rewarded ads | The house's 10% of everything spent |
| What money can never buy | A later bell or better odds | A later bell or better odds |
| Status | Proposed | Proposed, pending the Croatian consultation |

Built today: points only, one point shown as one satoshi, no ledger, no Lightning, no withdrawal.

### Rules of the Order

| Rule | Status |
|---|---|
| No entry ticket. Players buy lamp oil and gear instead. | Decided. Built (3D): a kit, lamps and oil. |
| The Order always sells. A player cannot sell anything for more than he paid. | Decided. Selling to players is built; players cannot sell anything yet. |
| The house always takes its cut: 10%. | Decided. Built (3D), taken twice: 10% of sales to the Order's counter, and 10% of what is carried out or caught to the studio. Together about 21 to 25% of what players spend, by the projection. |
| 5% of everything goes to the Great Vault. | Decided. Built at 0.3% of sales and 2.4% of caught bags. |
| Gear wears out and must be repaired or replaced. | Decided, not built |
| Miners are paid for whatever they bring up, minerals included. | Decided. Built for amber only; minerals are counted, not paid. |
| A player stays in the minus unless he dares to go deeper. | Decided. Built (3D): shallow runs come out ahead about one time in four. |
| Transactions stay off the Bitcoin chain, so a fee never exceeds the amount. | Decided. No transactions exist yet. |
| Ore in a caught miner's bag returns to the pot. | Built (3D): 87.6% returns, the rest to the studio and the Vault |
| The split is printed on screen for every player. | Partly built: the stall shows what the mine and the Vault hold, not the split |
| 1,000 sats covers two to four runs. | Undecided. Built today: a 1,000 kit holds three lamps, and a lamp lasts one block however many trips. |

### Where everything comes from and where it goes

| Thing | Comes from | Goes to | Status |
|---|---|---|---|
| Sats or points | Ore carried out; mineral buy-back; the Engine House purse | Oil, gear, repairs, engines, buildings | Built: carried out, spent on the kit, lamps and oil |
| Lamp oil | Bought from the Order | Burns below ground | Built |
| Food | The Order's grain, from the green ring | Eaten by the family once a day, also while the player is away | Decided, not built; price not set |
| Bitcoin ore | The mine pot, spread deeper for more value | Becomes sats or points at the hatch; lost if the bell catches you | Built (amber in 3D) |
| Amber crystal | Common on every level | Lamp works; sold to the Order | Built as a mineral in the cutaway; no use yet |
| Iron | No glow, twice the weight | Forge, repairs, rails and supports | Built; no use yet |
| Silver | Rare, the deeper levels | High-mark engines and late upgrades | Built; no use yet |
| Coal | A deposit, proposed with the Engine House | Burned by engines at every bell | Built as a deposit (3D); no use yet |
| Relic | One per mine, below level 9 | The reliquary; a name on the wall | Not built |

### The economics of one shift

The design, to be tuned by playing. *The ore values are built in the cutaway.*

| Zone | Levels | Ore value per node | Chance the bell catches you |
|---|---|---|---|
| The Workings | 1–3 | 1 | About 1 in 4 for 3 minutes below |
| The Wet Levels | 4–6 | 3 | About 4 in 10 for 5 minutes below |
| The Crystal Galleries | 7–9 | 8 | Rising |
| The Deep | 10–12 | 20 | About 6 in 10 for 10 minutes below |

- A basic shallow shift costs about 330 sats in oil. Deep runs cost 1,000 or more. *Built differently: a lamp is 300 for the whole block, oil 50 a measure.*
- Break-even sits around level 6 or 7. Above it, the average player loses a little; below it, the brave are paid by the cautious.
- A full bag moves at half speed, so greed raises the risk without any hidden rule. *Built.*
- The odds come from the 10-minute average of real Bitcoin blocks. Nobody can change them, including us. *Built.*

What the simulator found for the 3D rules (100,000 shifts per strategy; a simulation, not real players):

| Finding | Figure |
|---|---|
| Best strategies return | About 95% of what they cost |
| Typical strategy returns | About 70 to 87% |
| Caught on a shallow run (levels 1 to 3) | 9 to 22% of shifts |
| Caught on a deep run (levels 10 and below) | 33 to 44% of shifts |
| Small shaft, about 10 miners | Diving to levels 8 to 13 and picking on the way up pays best |
| Full shaft, 50 or more | No strategy stands out |
| A lone Vault runner among 200 miners | 98% return; ten racing each other, 8 to 30% each |
| A relay pair (one dives, one carries out) | About a fifth of the cost |

Projection for 100 miners in every block, around the clock: about 4.3 million points paid in a day, about 78% back to miners, 11% to the studio, 10% to the Order's counter.

### The Engine House

Proposed. Nothing built. Engines turn the bell into income for those above ground.

- The Order sells listening engines in four marks. Each has a draw, which stands for hash rate.
- At every bell the Order pays a purse, split by each player's share of the total draw.
- Engines burn coal, need cooling water from the Wet Levels, wear out, and can run at a loss.
- More engines in town means a smaller share each, like real mining difficulty.
- One player's share is capped. Engines never change the bell or the odds in the mine.
- Whether engines earn while the player is away, and at what rate, is undecided.
- Legal flag: in the sats version, selling machines that pay a yield may look like an investment scheme.

### Why it holds together

- Nothing is created from nothing. Every sat paid out was first paid in by a player. *Built and checked by the simulator and the server.*
- The house earns its share whether players win or lose, so it has no reason to cheat the bell.
- Sinks are constant: oil burns, gear wears, engines eat coal. Savings cannot pile up without play. *Built for lamps and oil only.*
- The Great Vault grows with every purchase and gives the season its ending. *The Vault is built; the season's ending is not.*

### Open questions

- [ ] Choose the split: the design's 70 / 15 / 10 / 5, or the 89.7 / 10 / 0.3 the simulator tuned.
- [ ] Decide whether the house takes a tenth once or twice (on sales and on what is carried out).
- [ ] Decide whether minerals are bought back, and for how much.
- [ ] Decide how many runs 1,000 sats should cover.
- [ ] Decide what the Great Vault pays, to whom, and when.
- [ ] Decide whether engines earn while away.
- [ ] Decide which build becomes Blackridge: the 3D rules (15 levels, weight, amber) or the cutaway's (12 levels, slots, Bitcoin ore).
- [ ] Take the gear-sale model and the Engine House yield to the Croatian legal consultation.
- [ ] Set the price of food in satoshis, and check it against what a typical miner gets back.
- [ ] Decide what happens when the pantry is empty.
- [ ] Decide whether a family may keep a small plot, or the Order's grain is the only food.
- [ ] Settle the clash between "the mine is the only place money comes from" and income above ground (family jobs, engines).
- [ ] Decide how many relics a mine holds, now that there are to be many more than one.
- [ ] Decide whether telling a relic's story is the finder's choice or automatic.
- [ ] Take the pantry that empties while a player is away to the legal consultation.

## Art direction

Blackridge is a painted, side-on mine lit only by the miner's lamp: darker than anything in the mining category on Play, and readable at arm's length on a phone. The look target is the "run back up the ladder" cutaway painting. The phone layouts are in Blackridge: Play Store screens.

### Our style

| Element | Rule | Status |
|---|---|---|
| View | Side-on cutaway; the miner runs level by level, like This War of Mine | Decided. Built (cutaway, and 3D seen side-on). |
| Rendering | Rich hand-painted sheets, not flat or cartoon | Decided. Built: painted sheets (cutaway); 3D models with a painted surface, town and Vault (3D). |
| Light | The lamp is the only light below ground. Everything else is fog of war. | Decided. Built. |
| Bitcoin ore | Looks unlike every other deposit, and is the only glimmer seen through fog | Decided. Built. |
| The bag | Flat when empty, half at 1–6, full at 7–10 | Built (3D): empty, half and full models |
| Sound | Real recordings only. The bell alone marks the end, then silence. | Decided. Partly built: recordings in One Bell only. |
| Palette | Near-black brown ground, lamp amber, bone-white text; bright orange reserved for the ore that pays | Proposed. In use in the 3D build. |
| Interface | Thin gold-edged panels, serif numerals, very little text | Built. The small lines under the 3D top bar overlap and are hard to read. |
| Motion | Animated miner from the 3D model, rendered to sprite sheets | Built (3D live model; sprite sheets in One Bell). No stumble. |
| Surface | A storm over the company town, the Vault on the cliff, porters on the stairs | Built (3D) |

### What Play Store players expect

| Expectation | How Blackridge meets it | Status |
|---|---|---|
| Portrait, one thumb | Controls in the bottom third; the tunnel fills the top | Partly built: tap where to go (3D); portrait is cramped and the game asks for landscape. One Bell is portrait. |
| Playing within ten seconds | A guided first shift, no long intro | Not built: a line of key hints only |
| One clear goal per screen | Get out before the bell | Built |
| Big numbers, little text | Block clock and risk percentage as the two largest things on screen | Built |
| Something earned while away | The Engine House purse | Not built. One Bell's workshops run while the game is closed. |
| A fair free game | Nothing sold changes the bell or the odds | Decided |
| Store pictures that explain the game | Real play with one short caption each | Not made |

### Staying dark without losing players

- Dark games do well on Play when silhouette and sound carry the mood, as Limbo and Grim Soul show.
- Every screen keeps one bright focal point: the lamp, the ore, or the hatch.
- Text never sits below a 4.5 to 1 contrast against its ground.
- The portrait screen shows less tunnel to each side. The fog makes that a feature: you cannot see what is coming.
- Store screenshots are brighter than the game itself, since a store page is judged in a second.
- The darkness is in tone, not gore. That keeps the age rating low.

## Research sources

Search listings read on 23 November 2026. Revenue and download figures are estimates by the named trackers.

- AppBrain: Idle Miner Tycoon stats
- Sensor Tower: Idle Miner Tycoon overview
- Google Play: Deep Rock Galactic: Survivor
- Pocket Gamer: Deep Rock Galactic: Survivor out now
- Antihero Studios: mobile extraction shooters compared
- Antihero Studios: upcoming extraction games on mobile
- Google Play: Grim Soul
- Android Police: dark and atmospheric Android games
- MWM: mobile game monetization
- Galaxy4Games: monetization trends 2026
- ASOHot: retention benchmarks
- Game Growth Advisor: retention benchmarks
- Android Developers Blog: blockchain-based content on Google Play
- CoinGeek: Google Play's ground rules for NFT games
- My App Monitor: Google Play blockchain policy update
