# One Image: Rain Starts the Second the Laundry Goes Out

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/cendelobening/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/cendelobening/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)

A single 1024×1024 frame of the exact betrayal: fresh laundry just hung under a smiling sun, one enormous smug rain cloud parked precisely over the clothesline, the first fat drops splashing onto the shirts, and the owner below clutching his head in disbelief next to the just-emptied basket. The whole scene is drawn procedurally in pure-stdlib Python — the PNG encoder is hand-written with `zlib` and `struct`, no Pillow, no assets, no text — and the output is byte-for-byte deterministic on every run.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` when `/output` exists, otherwise `./entry.png` (mode 0644).
