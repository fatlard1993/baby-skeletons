# Baby Skeletons

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/baby-skeletons"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Now and then a skeleton comes out half-size: frailer, with a weaker bow, still firing whatever its kind fires, and once in a while riding something.

![A baby zombie beside a baby skeleton, a baby stray and a baby wither skeleton holding a wooden sword, all the same small size, each a big head on a short body](screenshots/baby-skeleton-model.jpg)

Zombies have had babies for as long as anyone can remember, and they are the most frightening thing a zombie does. Skeletons never got them. This gives every kind of skeleton a baby: a small thing that is harder to hit than it is to kill, and that now and then turns up on a chicken, a goat kid or a frog, the way a baby zombie turns up on a chicken.

Each is drawn as a baby, a big head on a small body, not a grown skeleton shrunk.

## What to expect

- **Every hostile skeleton in the game has babies**: the skeleton, the stray, the bogged, the parched and the wither skeleton. A baby keeps everything its kind has, because it is that kind.
- **Half the size and half the health**, with a weaker bow. Only a baby that fights hand to hand is quick.
- **About one skeleton in twenty comes out a baby**, the same odds as a baby zombie. For a baby for certain, use a spawn egg on a grown skeleton.
- **There is no growing up.** A baby skeleton stays one.
- **It drops what a grown one of its kind drops**, and is worth two and a half times the experience.

**A baby rides as often as a baby zombie does.** Every kind rides a chicken, as a baby zombie does. Where a kind has an animal of its own country, it rides that instead:

![Baby skeletons of every kind riding chickens, and in front of them a baby skeleton on a cave spider, a baby stray on a goat kid, a baby bogged on a frog and on a mooshroom calf, a baby parched on an armadillo and a baby wither skeleton on a baby hoglin](screenshots/baby-jockeys.jpg)

## Learn more

- [The babies](docs/babies.md): which skeletons, what each fires, how big and how tough, its drops, the name Block Tip gives it, and what one looks like.
- [Spawning](docs/spawning.md): the odds, every way a skeleton is rolled, how to get a baby for certain, and the `baby_skeleton` tag for commands.
- [Jockeys](docs/jockeys.md): how often a baby rides, what each kind rides and where, how a mount behaves, and when a jockey despawns.
- [None of them is a new mob](docs/not-a-new-mob.md): for server owners, how a baby is the game's own skeleton at half the size, and what removing this mod leaves.

## For server owners

Server-side, and needs [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical); Pandorical carries the client's half.

### Pandorical

Pandorical is required on the server; the mod will not load without it. It introduces the mod to players who join, and tells returning players what changed.

**With Pandorical client-side**, babies are drawn with the baby model (see [What One Looks Like](docs/babies.md#what-one-looks-like)), from the Pandorical this mod declares as its minimum onwards.

**Without Pandorical client-side**, nothing about the babies is lost but their proportions. They are half-size on every client, vanilla included, because size is part of the game's own protocol.

On a vanilla client or one with a Pandorical too old to know babies, a baby is a grown skeleton at half size: the same height, with a smaller head and longer legs. Nothing else differs. The hitbox, the speed, the bow and the health are the server's, and the same for every client.

### Development

Building, the icon and the tests are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
