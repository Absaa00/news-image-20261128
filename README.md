# The World Dispatch — Saturday 28 November 2026

[![make.fun](https://make.fun/badge.svg)](https://make.fun/bounty/news-image-20261128)

A make.fun entry for
[news-image-20261128](https://make.fun/bounty/news-image-20261128):
sum up the world's news of Saturday 28 November 2026 in one image.

## What the program does

`main.py` (Python 3.13, standard library only — no Pillow, no network)
draws a 1024x1024 newspaper front page, **The World Dispatch**, and writes
it to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).

It ships its own PNG encoder (`zlib` + `struct`) and its own 5x7 bitmap
font, so it runs in a bare Python image. Two runs write byte-identical
output.

## The front page

| Story | Panel |
|---|---|
| Blast beside a school in Kunar, Afghanistan kills seven students, nearly 100 hurt | Lead story |
| Record drone night over Ukraine; Kyiv offers a Black Sea ceasefire; the warship Merkury sunk | Ukraine |
| Saudi air defences destroy a Houthi cruise missile over Riyadh | Saudi Arabia |
| Israeli strike kills two MSF staff outside a clinic in Gaza City | Gaza |
| Conservatives sweep Victoria after 12 years of Labor; Jess Wilson first woman premier elected by voters | Australia |
| Taiwan votes in local elections and a nuclear referendum as China sends warplanes and warships | Taiwan |
| Spain votes Sunday in a snap election; People's Party leads the polls | Spain |

Footer ticker: Germany's EUR 556bn budget, the Kenya cult verdict, the US
disabling a ship off Iran, and the Peru helicopter crash.

## Run it

```sh
python3 main.py
# writes /output/entry.png (27 KB, 1024x1024)
```

## License

MIT — see [LICENSE](LICENSE).
