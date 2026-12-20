# Santa's Reindeer Caught Napping

![bounty](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)
![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/inikangai14-sys/makefun-reindeer-napping/rank.svg)
![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/inikangai14-sys/makefun-reindeer-napping/reward.svg)

A wordless Christmas Eve gag for the make.fun bounty
[One Image: Santa's Reindeer Caught Napping on the Job](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df):
a giant reindeer sprawled fast asleep on a snowy rooftop — head on the gift
sack, tongue out, snore bubbles rising, one harness strap fitted with bells
and the other hanging undone — while a tiny Santa sits arms-crossed in the
waiting sleigh, boot tapping. A snoozed alarm clock near midnight sits in
the snow. Not one written word in the picture.

- `draw.py` — the generator (PIL, supersampled, deterministic seed);
  renders `entry.png` (1024×1024) and `preview-300.png`.
- `main.py` — stdlib-only entrypoint; copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`).
