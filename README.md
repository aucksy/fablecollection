# Lucent: eleven living watch faces for Wear OS 6

![All eleven faces](lab/eleven.webp)

| Face | What it does |
|---|---|
| **Soleil** | A sunray dial. Tilt it, and the light runs round the metal. |
| **Horizon** | The sky of the hour you are in, over quiet hills. |
| **Overprint** | Two inks. Where the numbers cross, a third colour appears. |
| **Abyss** | A dive watch. Water light by day. After dark, the dial glows. |
| **Selene** | Tonight's real moon, in a field of stars. |
| **GT** | A racing chronograph. Your steps and your battery are the small dials. |
| **Pulse** | A glass ball of light that beats with your heart. |
| **Tourbillon** | The balance beats. The cage turns once a minute. |
| **Bloc** | A painting that paints itself again each minute. |
| **Filament** | The time burns in thin wire, in four glass tubes. |
| **Poise** | A hanging mobile. Its arms turn in the air to tell the time. |

Each face is a [Watch Face Format](https://developer.android.com/training/wearables/wff) file and pictures. No code runs on the watch.
Each one also has its own dim, quiet always-on picture.

## The parts

| Folder | What it is |
|---|---|
| `Lucent-*/` | The eleven faces, one Android project each |
| `forge/` | The art engine. One Python file draws one face: `python forge/soleil.py`. `look.py` shows it on the laptop, `board.py` shows many looks at once, `check.py` refuses what the watch does wrong |
| `lab/` | Real photos. Push to a `lab/...` branch: a Wear OS emulator wears each face in `lab/tour.txt` and photographs it |
| `player/` | Draws a face live on a phone, from the same file ([how](player/README.md)) |

The phone app and the watch app that send these faces to the wrist are in the Dialed project.

## The older faces

The other folders are the 43 faces from before. Nothing changed in them. Their notes: [SERIES-01.md](SERIES-01.md), [COLLECTION3.md](COLLECTION3.md),
[TWELVESIXTY-SERIES.md](TWELVESIXTY-SERIES.md).
