# Spawning

**About one skeleton in twenty comes out a baby**, the same odds as a baby zombie. That goes for every way a skeleton is finished spawning: the night, spawners, trial spawners, structures, a spawn egg on the ground and `/summon`. That includes the skeleton the game sits on a spider jockey and the parched it sits on a husk's camel, which the game finishes as ordinary spawns, so now and then a spider carries a baby. A skeleton trap's horsemen and a skeleton freezing into a stray are never rolled; a frozen baby skeleton becomes a baby stray, and a grown one does not shrink.

**For a baby for certain, use a spawn egg on a grown skeleton.** It hatches a baby of that kind, bow and all, the way an egg used on a zombie hatches a baby zombie. Or summon one already wearing the tag that makes it a baby: `/summon skeleton ~ ~ ~ {Tags:["baby_skeleton"]}`, with any kind of skeleton.

### Commands

Which skeleton is a baby is written on it as a scoreboard tag, `baby_skeleton`, which is what the `/summon` above sets. Tags are saved with the mob by the game itself and can be read or set with `/tag`. A skeleton that has the tag added by hand turns small the next time it loads.

A jockey put together by hand works the same, with the baby steering and its mount's own will put away: `/summon frog ~ ~ ~ {Passengers:[{id:"bogged",Tags:["baby_skeleton"]}]}`. Add the tag `baby_skeleton_mount` to the mount for it to despawn as a jockey does. Nothing climbs on anything by itself after it has spawned; a baby zombie does not either.
