# Morinus Traditional (Python 3)

The traditional Morinus astrology program — version 6.2 as released for Windows
in March 2014 — ported to Python 3 and wxPython 4 so it runs natively on Linux,
with additional tools for traditional astrology.

Morinus was written by Robert Nagy and is free software under the GNU GPL v3.

This branch, `main`, is the program with the additions below. The
[`clean-port`](../../tree/clean-port) branch is the 2014 program ported as it
was, with nothing added (Swiss Ephemeris 1.76).

## What's in it

Everything from the 2014 program: charts with clickable planets showing their
aspects and orbs, the seven traditional planets, tables (positions, almutens,
antiscia, aspects, fixed stars, lots, planetary hours, firdaria, profections,
primary directions…), revolutions, transits, syzygy charts, heliocentric
charts, elections, and its options.

Added in this version:

- **Tables → Planetary conditions** — sect by the Sun's true altitude,
  hayz/halb, synodic phase (combust, under the beams, cazimi), oriental /
  occidental, stations, motion, joys, latitude, Via Combusta, void-of-course
  Moon.
- **Tables → Antiscia** — two more columns show the planets standing on each
  antiscion and contraantiscion: in its sign, the whole degrees of the two
  adding up to 29 (10° Aries with 19° Virgo, or 19° Pisces).
- **Tables → Zodiacal releasing from Fortune / Spirit** — Valens's periods of
  the signs: levels 1 and 2 for a lifetime with the loosing of the bond, the
  places from the lot (angles and the peak) and the present period; click a
  level 2 period for levels 3 and 4. The method follows shin10567's Morinus.
- **Tables → Decennials** — Valens's periods of 10 years 9 months from the sect
  light, with levels 2-4 (click a level 2 period), after shin10567's Morinus.
- **Tables → Circumambulation** — the Ascendant directed through the bounds
  (Options → Terms) under the oblique ascensions of the birth latitude, a year
  per degree: distributors and the participants' bodies and rays, by age and date.
- **Tables → Heliacal phenomena and phasis** — for each planet the morning
  and evening first and last appearances nearest the birth (Swiss Ephemeris
  visibility) and the stations, with phasis within 7 days of the birth.
- **Tables → Fixed stars on the angles** — the stars (Options → Fixed stars)
  rising, culminating, setting or anticulminating within 30 minutes of the
  birth, and the paranatellonta of the birth day: a planet and a star on
  angles within 4 minutes.
- **Tables → Dodecatemoria calculator** — the dodecatemorion of any degree.
- **Options for the added techniques** — Options → Zodiacal releasing,
  Decennials, Circumambulation, Heliacal phenomena, Fixed stars on the angles,
  Antiscia, Places and time zones, Windows and errors (kept in
  `Opts/traditional.json`); every option has a help text, and these and
  Morinus's own options dialogs have a **Defaults** button.
- **Copy as text** in the popup menu of every table, **arrow keys** to step
  return and transit charts, windows reopen at their last size and position,
  and unexpected errors are shown and written to `morinus-error.log`.
- **Tables → Temperament** — the temperament worksheet with every factor and
  its points.
- **Tables → Hyleg and alcocoden** — the hyleg candidates
  in order (by day the Sun, the Moon, then the Ascendant or Fortune by the
  prenatal syzygy, then the syzygy), each with the reason it is taken or
  rejected; the alcocoden (the ruler of the hyleg's place that aspects it,
  the highest dignity first) with its planetary years, its Porphyry house
  strength and the conditions that shorten them. The hylegical places are
  whole-sign houses (checked on the charts of Princess Diana, Elizabeth
  II and Steve Jobs), or Porphyry houses (Settings). No length of life is
  computed.
- **Natures of the fixed stars** — Tables → Fixed stars, tab Natures: the
  planets each star is like, from Robson's 111 descriptions, with other
  writers' attributions apart and the star's position at the date of the
  chart; also in the star-angles tab and, for the stars conjunct each planet,
  in Tables → Planetary conditions. Stars Robson does not describe have no
  nature. Alnilam is given Jupiter and Saturn (the book prints Neptune and
  Saturn, which cannot be Ptolemy's).
- **Charts → Lunar returns of the year** — the lunar returns covering a solar
  year: the one in force at the solar return, every one beginning during the
  year, the last of which is in force at its end. Each row shows the return's
  Ascendant and its whole-sign house in the solar and natal charts;
  double-click opens the return.
- **Divisions (Valens)** — right-click a solar return chart and choose
  *Divisions (Valens)*. The seven fixed planetary periods start with the lord
  of the annual profection and follow the solar planets in secondary zodiacal
  order. The table shows UTC boundaries and each ruler's solar house; the last
  ruler covers the remaining fraction of the solar year. Solar directions are
  already available from the same popup under *Primary Directions*.
- **Monthly solar revolutions** — in the same solar-chart popup, open an
  optional list of twelve Sun returns (the annual return plus eleven monthly
  returns at the natal degree in successive signs). Double-click opens a chart.
  The current implementation supports tropical charts.
- **Repeated natal configurations** — right-click a solar return and open the
  optional *Repeated natal configurations* search. It finds the same named
  traditional planet pairs forming the same Ptolemaic aspects in both natal
  and solar charts; complete three-planet aspect patterns are listed on their
  own tab. A pair repeats when it is configured in both charts by the
  rule of Tables → Aspects (the larger planetary orb, three degrees across a
  sign boundary, each chart's own zodiac); an optional limit narrows the list.
  You can also search repeated zodiac signs and whole-sign houses, or restrict
  results to the annual profection ruler. No extra aspect marks are drawn on
  the chart. Reception and application are not assessed here.
- **Steppers** (right-click in a chart window) — *Step solar/lunar returns*
  moves to the previous or next return; *Step time* moves transits over the
  natal chart by seconds up to years.
- **Duads on bi-wheels** — with dodecatemoria chosen in Options → Appearance I,
  return and transit charts show their duads in an outer ring.
- **Lots** — any number of lots (was 40) and names up to 40 characters; a
  Day/Night selector in Tables → Lots and in Options → Lots shows each lot as
  it applies to day or night charts (both open on the chart's sect).
  `tools/arp_lots.py` converts Solar Fire `.arp` Arabic-parts files, and
  `tools/merge_lots.py` merges them into your lots:

  ```sh
  python3 tools/merge_lots.py --arp parts.arp --dry-run
  ```

- **Automatic time zones** — a button in New Chart / Edit Data looks up the
  time zone and daylight saving for the birth date and place (offline);
  see [below](#automatic-time-zones-birth-data).
- **Offline atlas** — the place search (the place button in New Chart) looks up
  your own places and 236,000 others as you type, without internet; see [below](#offline-atlas).

The planetary conditions and the temperament come from
[hor-tools](hor_tools/VENDORED.txt) (vendored in `hor_tools/`), run on
Morinus's own Swiss Ephemeris through `swe_compat.py`.

## Install

### Windows

Download `MorinusTraditional-…-setup.exe` from the
[latest release](https://github.com/Cybergnostic/morinus_traditional_python3/releases/latest)
and run it. It installs for the current user (no administrator rights needed)
into `%LOCALAPPDATA%\Programs\Morinus Traditional`, where your settings,
charts and places are kept; updating or uninstalling leaves them in place.
The `.zip` in the same release is the same program to run from any folder.

Once a day Morinus looks for a new version (Settings → Windows and errors turns
this off; Help → Check for updates looks at once). On Windows it fetches only
the changed files when it can and installs them after you close it. On Linux
and macOS it opens the download page.

### macOS

Download the disk image for your processor (`arm64` for Apple silicon, `x86_64`
for Intel) from the same release. It is not signed by Apple: after the first
attempt to open it, choose *System Settings → Privacy & Security → Open Anyway*.

### Linux

You need Python 3.10 or newer, wxPython 4.2, Pillow, and a C compiler with the
Python headers for the Swiss Ephemeris module:

| Distribution    | Command |
|-----------------|---------|
| Debian / Ubuntu | `sudo apt install python3-wxgtk4.0 python3-pil python3-dev python3-setuptools python3-venv gcc` |
| Fedora          | `sudo dnf install python3-wxpython4 python3-pillow python3-devel python3-setuptools gcc` |
| Arch            | `sudo pacman -S python-wxpython python-pillow python-setuptools gcc` |

Then, in the Morinus folder:

```sh
./install.sh
```

This sets up a Python environment in `.venv/` inside the folder (it uses the
distribution's wxPython and Pillow and adds `timezonefinder` for automatic
time zones, so nothing is installed into the system Python), compiles the
Swiss Ephemeris module, downloads the offline atlas (about 14 MB, built into
`Res/atlas.db`) and adds "Morinus" to the application menu.
Start it from the menu or with `./morinus`. Run `./install.sh` again after
updating; `./install.sh --update-atlas` also gets the latest atlas.

Morinus runs from its folder, which must be writable: settings are kept in
`Opts/`, charts in `Hors/`, and your place list in `Res/placedb.dat` (the
shipped list is `Res/placedb-default.dat`). None of these are tracked by git.

Positions come from Swiss Ephemeris 2.10 (JPL DE431 data, current ΔT); the
data files in `SWEP/Ephem/` give full precision from 5400 BC to 5400 AD.
Compared with Morinus 6.2 (Swiss Ephemeris 1.76), modern charts differ by less
than 0.2" for the planets and 2" for the angles; charts of earlier centuries by
up to about a minute of arc, from the newer ΔT. The `clean-port` branch keeps 1.76.
Fixed stars come from the 2.10 catalogue (`sefstars.txt`), each listed once and
with the names Morinus 6.2 used (Bungula, Gemma, Asellus Australis, ...).

### Coming from the Windows version

Copy your `.opt` files into `Opts/`, your charts into `Hors/` and your
`placedb.dat` into `Res/`. Charts, settings and the place list load unchanged,
and files saved here can still be opened by the Windows program.

## How this version was made

No source code was published for the 2014 Windows build, so it was recovered
from `morinus.exe`, a PyInstaller bundle of Python 2.7 bytecode:

1. The 164 Morinus modules were extracted and decompiled. Every module was
   recompiled with Python 2.7 and compared with the original bytecode:
   148 are byte-identical; the other 16 differ only in unreachable code,
   constant-table order or compiler optimisations. Eighteen functions in
   which the decompiler had misplaced statements were corrected until their
   bytecode matched the original. Thirteen modules unchanged since the public
   2012 source use that source with its comments; elsewhere the original
   comments could not be recovered.
2. The recovered program was run under Python 2.7 to produce reference results
   (`tests/reference/py2.json.gz`), then ported to Python 3, wxPython 4 and
   Pillow. The port reproduces every reference value; integer divisions whose
   meaning changed in Python 3 were found by tracing the program under
   Python 2's `-Qwarnall` and by instrumenting the GUI.

The first commit is the recovered Python 2 program.

## Known issues

- A selected fixed star that the 2.10 catalogue no longer has (the solar apex,
  Barnard's star, kappa Ceti, kappa Coronae Borealis) is listed as not in the
  catalogue.
- Saving primary directions as text fails for the Campanian method: the
  export has no name for it. This is in the original program and is left
  as is.
- On Linux the chart notes field has no length limit (GTK cannot enforce one).
- Above the polar circles the Swiss Ephemeris cannot calculate Placidus or
  Koch houses and falls back silently; the sect of a chart in polar day or
  night comes from Morinus's semi-arcs. Use Whole Sign houses there.

Fixed from the original: Placidian under-the-pole directions from transit and
revolution windows (a misspelt attribute stopped the calculation); the Lots
table showing the luminary of the time reversed; uninitialised string
buffers in the Swiss Ephemeris module; and the planetary day and hour, which
were wrong for Julian-calendar dates and for births between local mean
midnight and midnight of the zone time (about 6% of births between 22:00 and
03:00 at Belgrade): the day ruler is now that of the sunrise beginning the
planetary day. It counts in the almuten of the chart and in lots by the hour.
Clicking a year of a zoomed profections table to open its months failed with
"'float' object cannot be interpreted as an integer" (since the table zoom).

## Traditional defaults

A new installation starts with these traditional choices, and every one of them can
be changed in Settings:

- almutens: all three triplicity rulers score, Mercury is exalted in Virgo,
  Ibn Ezra's house points (I 12, X 11, VII 10, IV 9, XI 8, V 7, II 6, VIII 5,
  IX 4, III 3, XII 2, VI 1) and the rulers of the day and hour;
- the seven Hermetic lots (Fortune, Spirit, Necessity, Eros, Courage,
  Victory, Nemesis), reversed by night;
- one sect for every table: the Sun above the horizon or up to the day/night
  orb (3 degrees of its diurnal arc, about 12 minutes) below it. When the Sun
  is within 30 minutes of arc of the orb, a dialog asks whether the chart is
  diurnal or nocturnal (Settings > Sect, conditions and temperament);
- swift and slow against the traditional mean daily motions;
- the temperament with the Sun's quality by season and the Moon's by phase,
  orbs of 6 degrees, and the Almuten Figuris of Tables > Almutens.

The sidebar's Time lords also show the participators of the annual profection
(natal planets in the profected sign, otherwise those of the solar return) and
the ruler of Ptolemy's age; the profection year changes at the solar return.

## Tests

```sh
python3 tests/refdump.py . /tmp/py3.json                         # Morinus 6.2 settings, see below
python3 tests/refcompare.py tests/reference/se210.json.gz /tmp/py3.json
python3 tests/check_arp_lots.py parts.arp                        # Solar Fire conversion
xvfb-run python3 tests/guismoke.py /path/to/copy /tmp/smoke [--variant 1|2|3]
```

`refdump.py` computes a set of charts and dumps every value; `refcompare.py`
compares them with a reference: `se210.json.gz` is this version's (Swiss
Ephemeris 2.10), `py2.json.gz` the recovered Python 2 program's, which the port
matched exactly with Swiss Ephemeris 1.76 (the `clean-port` branch). The dump
uses the settings of Morinus 6.2 (Placidus houses, the original aspect
algorithm), whatever the defaults of new configurations and `Opts/` hold, so
it checks the calculations themselves. `guismoke.py` opens a chart and
triggers every menu command and popup-menu item (run it on a copy of the
folder, since it saves options).

## Traditional aspects: A3 planetary connections and event chronology

Use **Tables → Aspects** (F8). The **Connections** tab works in natal,
horary, electional, solar-return and other chart types. On opening the tab,
Morinus automatically scans a 90-day event horizon, including the seven
traditional planets' major aspects, stations and sign ingresses. It lists
only chronologically verified **translation of light** and **collection of
light**, with exact UT contact times. A messenger/feeder reaching another
contact, station or ingress first invalidates that candidate and suppresses
it from the table. An absence of a matching perfection within the selected
horizon also suppresses that candidate rather than claiming success.
Use **Search days** and **Analyze connections** to rescan 1–180 days.
Light is translated or collected only between
planets that cannot connect themselves: two planets that apply to each
other in the chart meet anyway and are not listed.
No receptions are required by this initial geometric filter. The Classic
matrix remains available. Under Whole Sign or Equal houses, the Classic matrix hides
the six intermediary house-cusp aspect columns; quadrant-like systems keep them.
The Ascendant/MC and the original planetary matrix are unaffected.

Open **Horary perfection** to choose two planets as significators, set an
event horizon (1–180 days, 30 by default), and click **Analyze timeline**.
The Swiss Ephemeris scans the days **following the chart's date** (not the
current calendar date), refining actual aspect perfections, planetary stations
and sign ingresses. The timeline reports all such events involving either
selected significator. The Horary scan is independent of the Connections tab
and does not alter its selected time horizon. The horary scan starts when
**Analyze timeline** is clicked; Connections are computed on first opening
their tab or when **Analyze connections** is clicked.

**Interpretive boundary:** "Candidate" means a configuration at the chart's
date, "Chronologically supported" means no earlier listed planetary
contact/ingress/station for the moving planet, "Needs review" flags earlier
events, and "Unverified" means no matching perfection found within the
selected horizon. A preceding contact, ingress, or station is **not**
automatically a valid prohibition, frustration or refranation. The **Perfection and impediments** list now classifies the originally
applying contact between the selected significators. It separately shows:
**prohibition** when a faster third planet contacts both significators in
sequence before their own perfection, **frustration** when the slower
significator first conjoins another planet, and **refranation** when an
initially applying planet reverses and withdraws before the contact.
It also lists earlier contacts, stations, and sign changes; a single
early contact is not automatically labeled prohibition. Actual planetary
positions after a station are checked before refranation is asserted.

This is a **chronological and classical-pattern assessment**, not an
automatic yes/no judgment. Reception, accidental dignity, sign/house context,
and source disagreements remain for the astrologer to judge, including
whether an intervention delays, redirects, or denies the matter. Events
after an ingress may represent new circumstances. The initial application
must be present in Morinus's current aspect matrix, and contacts of a
different Ptolemaic type do not fulfill the original application.
Natal translations and collections should not be read as event predictions.
Only the seven visible planets participate.

Reference for the distinctions: William Lilly, *Christian Astrology*,
part I pp. 110–113, and the Graeme Tobyn review of earlier horary
perfection doctrines:
https://www.skyscript.co.uk/tobyn2.html

Additional tests:
`python3 -m unittest discover -s tests -p 'test_horary_impediments.py' -v`

Calculation-level tests:
`python3 -m unittest discover -s tests -p 'test_light_perfection.py' -v`

## Traditional aspects: A4 Hellenistic configurations

In **Tables → Aspects → Hellenistic**, select one of two sub-tabs:

- **Domicile witnessing** lists all seven traditional planets and
  **each of their domiciles** (12 rows total). For every domicile it shows
  the planet's sign and the whole-sign witnessing relation (co-presence,
  sextile, square, trine, opposition or aversion). As a rule:
  a planet is **not averse** to its domicile when the two signs are joined
  by antiscia, contra-antiscia or a common ruler (Venus in Libra and
  Taurus; the Moon in Gemini or Sagittarius and Cancer). An aversion is
  **mitigated** by a mediator, a planet that sees both the averse planet
  and its domicile by a Ptolemaic aspect (sextile, square, trine,
  opposition; not co-presence, not antiscia) and is neither cadent nor
  combust, or by **verified** A3 translation/collection with an occupant of
  the domicile. The status is Witnesses, Not averse, Mitigated or Averse.
  In a natal chart seeing is enough; horary judgment (which requires the
  mediator to apply) is left to the astrologer.
- **Rays & domination** shows **one entry per planetary pair**, cast by
  the planet that is actually faster in the chart (it is judged
  dexter and sinister from the faster, applying planet; the natural order
  only breaks a tie). The *Overcoming* column names the planet in the 9th,
  10th or 11th sign from the other, whichever of the two it is (Saturn in
  the 10th from the Moon overcomes the Moon), configured or not; the 10th
  (square) is the decisive one. *Motion* gives the application or
  separation of a configured pair. **Aktinobolia**: the faster planet
  overcomes the slower within 3° of the exact aspect, applying or
  separating, and is struck by the overcome planet's ray.

Opening Hellenistic uses the same 90-day A3 verified-light search when
no search has run. Change the horizon under **Connections** and choose
**Analyze connections** to recalculate any mediated-aversion testimony;
the two views share the same results rather than separate calculations.

A4 follows the Hellenistic sign rules and aligns
its underlying geometry with the existing `hor_tools/analysis` helpers,
without importing `hor_tools`' separate `swisseph` dependency into Morinus.
The interface intentionally contains no interpretation tutorials or
yes/no judgments.

Focused tests:
`python3 -m unittest discover -s tests -p 'test_hellenistic_aspects.py' -v`

## Traditional aspects: A5 cross-chart analysis

In **Charts → Multi-wheel**, select the charts for the centre and 1–3
outer rings. Click **Cross-chart aspects...** in the viewer toolbar to
open the independent A5 comparison table.

The table compares **Chart A** and **Chart B**, which can be any two
currently active slots (radix, solar return, lunar return, transits, or
manually loaded natal). It includes all seven visible planets in both
layers, including Sun/Sun, Saturn/Saturn, etc. Columns identify the
two chart-specific planets, major aspect, exact deviation, whether it is
out-of-sign, the secondary planet's instantaneous motion relative to the
**fixed** degree of the planet in Chart A, and **directed receptions**
(A receives B versus B receives A). It uses the active Morinus essential
dignity tables and separately derived chart sects; full orbital
application across historical chart dates is never inferred.

Planet filters and **Receptions only** are available. **Copy table**
exports tab-separated rows. A single chart object cannot be compared
with itself in two different ring slots; the window reports that selection
instead of fabricating 49 self-aspects. The window refreshes from the
currently selected multiwheel slots when reactivated and when Recalculate
is clicked. It does not reassign chart slots or edit their calculated data.

The existing multiwheel **Aspects between: Inner and ring N** drawing now
uses the same `crosschart_aspects.analyze` engine rather than its former
independent average-orb algorithm. The A1 Traditional / Custom /
Legacy presets, larger/average planetary orbs, strict/3-degree
out-of-sign allowance, and seven-planet scope are consistent in both
places. Other multiwheel drawing layers are unchanged.

Focused tests:
`python3 -m unittest discover -s tests -p 'test_crosschart_aspects.py' -v`


## A5 extension: planetary aspects to ASC, MC and Lots

The **Tables → Aspects** workspace now includes **Angles** and **Lots**
tabs immediately after planetary Contacts. Angles cover planetary
aspects to both ASC and MC, regardless of house system; intermediate
house cusps remain absent for Whole Sign and Equal. The Lots tab
calculates aspects for configured, visible Lots using each chart's
existing Lot longitudes. Both tables have aspect/orb/sign information
without reception, translation, collection or horary-perfection columns.
The Lots tab can filter by named Lot.

The **Cross-chart aspects...** window within Multi-wheel contains three
tabs: **Planets**, **Angles** and **Lots**. Chart A/B selectors remain at
the top. Both planet-to-point directions are computed independently:
A planet → B ASC/MC/Lot, and B planet → A ASC/MC/Lot. The point rows
explicitly label their owning chart, and have no spurious receptions or
cross-epoch motion. The planet filters apply to the planet in the
respective source chart, not the target point; the Lots tab has a name
filter. The existing Planets tab remains unchanged.

Point aspects reuse the A1 planet orb, **halved**, with the traditional
sign-contact and out-of-sign boundary rules. Points have no orb of their
own. The Legacy preset instead uses half of Morinus's stored planet
orb. Signs and ayanamsha come from each chart; Lots already stored with
sidereal correction are not corrected twice. If a Lot is calculated using
Morinus's **lotsusehouses** whole-sign formula option, only its
**whole-sign aspect** is reported, with no fictitious degree orb or
application. Such Lots produce no degree-aspect wheel lines.

In Multi-wheel's **Point aspect lines** row, two independent opt-in
toggles draw planet-to-ASC/MC and planet-to-Lot lines using the same
engine, with either **Inner chart only** or **Inner and ring N** selected
under *Aspects between*. Both directions are drawn in cross-ring mode.
The toggles are off by default, and PNG exports respect their values.
A point participates only as the target of a planetary aspect.

Focused tests:
`python3 -m unittest discover -s tests -p 'test_point_aspects.py' -v`


## Multiwheel: non-destructive chart visibility and aspect-line controls

Each of the four **source slots** (Inner chart, Rings 1–3) has its own
visibility checkbox, checked by default. Uncheck a slot to omit that
chart from the **rendered wheel only**. All source charts, SR/LR links,
date controllers, and slot assignments remain unchanged. The first
visible assigned slot becomes the displayed centre and the others
become contiguous outer rings in original slot order. Thus, with
Radix/SR/LR assigned, hiding Radix displays an SR/LR bi-wheel; rechecking
it immediately restores the radix-centred tri-wheel. Changing the
source count is *not* needed. At least two visible charts are required;
unchecking a second-to-last chart is rejected.

The profection and Firdaria calculations remain anchored to the
original natal and return sources; only visible chart-specific marks
and tinted sign bands are remapped to the rendered ring positions.
Their global legend remains intact. Exported PNGs use **exactly the
same visible chart stack and aspect settings** as the on-screen wheel.

The top toolbar no longer displays **Aspects between** or **Point aspect
lines**. Instead, open **Cross-chart aspects...**, where the compact
**Wheel aspect scope** selector chooses the visible centre alone, or
the centre and a particular visible outer ring. The independent
**Planet–planet**, **Planet–ASC/MC**, and **Planet–Lots** checkboxes
enable only their own line types. They are all unchecked by default,
so ordinary chart inspection remains visually uncluttered. The
comparison tables are available regardless of chart visibility or
these drawing settings; hidden slots are still selectable for
comparison if desired.

Pure regression tests:
`python3 -m unittest discover -s tests -p 'test_multiwheel_visibility.py' -v`

Focused GUI smoke:
`python3 tests/guismoke.py <app_copy> <results_dir> --multiwheel-only`


### Return navigation and dependent-chart preservation

**Returns + transits** remains a permanent notebook tab. The sidebar's
**Return navigation** remains visible even when there is no selected
SR/LR; its controls display inactive placeholders until charts are linked.
The return arrows and transit controller remain present (disabled where
their chart type is not currently selected), not conditionally removed.
Temporarily hiding a wheel layer never changes its SR/LR/transit source
or disables navigation.

Selecting a different natal chart in the original **Inner chart** source
slot rebases assigned solar/lunar returns and transits to that new natal,
preserving the SR year and manual transit time. If Ring 1 has **not**
been manually assigned and no matching solar return is present, Morinus
generates the current solar year for the new natal; the existing LR and
current-transit autofill then follows for tri-/quad-wheel layouts.
Explicitly assigned ring charts are never overwritten merely to
perform an autofill. The inner source picker preserves the user's
new natal selection when clearing a temporary non-natal override.

## Automatic time zones (birth data)

The Windows build and `install.sh` include what this needs. In **New Chart**
or **Edit Data**, enter the civil birth date/time and select a location
(or enter longitude/latitude). The time zone and daylight saving are filled in
by themselves, and follow when you change the date or the place, until you set
them by hand; **Auto time zone (date + location)** looks them up again. You are
asked only when the answer is doubtful: before 1970, at sea, and in the hour
the clocks go back. This works offline: the zone comes from `timezonefinder`'s zone
borders, or without it from the nearest place in the offline atlas (within
30 km).

Morinus stores a standard GMT offset and a separate one-hour daylight-saving
flag. The automatic lookup deliberately splits those values to avoid
counting summer time twice. You can change the values manually afterward.
Existing charts are never automatically rewritten.

Dates before 1970 are confirmed in a dialog: they require independent historical verification. BC dates and
Julian-calendar input are not supported by the automatic lookup. For a time
that occurred twice on the autumn clock change you choose summer or standard
time; a time skipped in spring is refused. Daylight saving that does not
fit Morinus's one-hour checkbox (such as Irish winter time, which IANA counts
as negative DST) is entered as the total offset with DST unchecked. Offsets beyond
Morinus's 12-hour field must be entered manually. The lookup does not change
Morinus's underlying .hor file format.

Run the isolated time-zone tests with
`python3 -m unittest discover -s tests -p 'test_auto_timezone.py'`.

## Offline atlas

The place search (the **Place** button in New Chart / Edit Data) looks in your
own places (marked ★) and in the offline atlas: every place in the world with 500 or
more inhabitants (about 236,000), from [GeoNames](https://www.geonames.org).
Names can be typed without diacritics (*Nis* finds Niš) or in other spellings
and scripts (*Nisch*, *Ниш*); add a region or country after a comma to narrow
it down (*Springfield, Illinois*, *Nis, RS*). It searches
as you type. Choosing a place fills its coordinates, altitude and present-day
standard time zone and adds it to your places list. For a place that is not in
the atlas use **Search online**, or **Enter the coordinates**.

Without `Res/atlas.db` the search is online only; build it with
`python3 tools/build_atlas.py` (or `./install.sh`).

## Releases

- **A release:** set `version.py`, write its section in `packaging/changes.md`,
  and push the tag `v<version>` to the public repository. `release.yml` builds
  the Windows installer, zip and small updates from earlier versions, the macOS
  disk images and the Linux archive, and publishes them with `latest.json`,
  which the program reads to offer updates (`updates.py`).
- **Morinus Classic** (the `clean-port` branch) is built by running
  `classic.yml` by hand; it publishes the release `classic`.
- The repository variable `SITE_URL` (optional) is the download page the program
  opens; without it, the release on GitHub.

## Credits and licences

- Morinus — Robert Nagy, GNU GPL v3 (`LICENSE`).
- Swiss Ephemeris 2.10 — Astrodienst AG, GNU AGPL v3 (`SWEP/src/LICENSE`,
  `SWEP/src/agpl-3.0.txt`); with it the program as distributed falls under the
  AGPL v3, which adds to the GPL that whoever offers it as a network service
  must offer its source too.
- hor-tools — Cybergnostic (`hor_tools/`).
- Atlas — [GeoNames](https://www.geonames.org), CC BY 4.0.
- Zodiacal releasing and decennials after [Morinus by shin10567](https://github.com/shin10567/Morinus-Source-Codes), GNU GPL v3.
