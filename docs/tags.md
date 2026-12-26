# Tags

Each face has a small file with its tags, so the faces can be filtered by how they look and what they show.

The file is `mockup/tags.json` in the face's folder, next to `sample.png`. A folder with only a built `.wfa`, like `Race2/`,
has it as `tags.json` beside that file.

```json
{"tags": ["pixel art", "animated", "weather"]}
```

## Tagging a new face

1. Copy the file from a face that is like yours.
2. Pick from the tags below, so that one filter finds every face of its kind. Two to six are enough.
3. Need a tag that isn't here? Use plain words in lower case, 24 characters at most, and add it to the table.

A face without the file still works. It only can't be found by tag. If `mockup/sample.png` is there too, the face also gets
a picture: draw it at 466 × 466 for each screen.

| Tag | Use it when |
| --- | --- |
| `minimal` | Little more than the time |
| `pixel art` | It's drawn in big pixels |
| `dots` | It's drawn in round dots |
| `analog` | It has hands |
| `animated` | Something moves after a wake or a tap |
| `game` | It looks like a game, or comes from one |
| `nature` | Animals, plants, the sea or the sky |
| `official` | It's Suunto's own face, kept as a backup |
| `weather` | It shows the weather or the temperature |
| `heart rate` | It shows your heart rate |
| `body resources` | It shows your body resources |
| `battery` | It shows the battery level |
| `sun times` | It shows sunrise and sunset |
| `training` | It shows your training |

There is no tag for steps, because every face here that isn't Suunto's own shows them.
