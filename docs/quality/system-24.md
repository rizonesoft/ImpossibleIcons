# System icons at 20 and 24 px

Input Brand `fdd3139`. Corrected art and renderer `d181956`. All 88 `icons/src/NAME.20.svg` and `icons/src/NAME.24.svg` drawings have a shipped PNG at their size. Until 25 December 2026 the 24 px drawing was shown at 20 px too, so older paragraphs describe that. The results below apply to Brand, separately from the OS comparison.

D06 T02 §6 reinspection at 6e80686 covered all sixteen revised main drawings against the small variants on both grounds. Fifteen 48 px references changed. The removable drive keeps its 48 px pixels but gains a continuous silver plug at 16, 20 and 24. Start now has a continuous backing at 20 and 24. The observed identities and verdicts stand. [Main inspection](system-main.md) lists all changes. Each measurement includes the 48 px RGBA digest.

December 2026 inspection after `11cf232`. I inspected all 88 names at 20 and 24 px against the 16 and 48 px references on both grounds. The PDF letters sit centrally inside the band. The package faces meet over a solid base. Wi-Fi and Update each use one gradient across their shapes.

21 December 2026 inspection (D06 T02 §15). The operator approved 24 redrawn drawings; I compared each changed view with its approved before and after picture and inspected it at actual size on #F3F3F3 and #202020. Eight 24 px drawings changed, seen at 20 and 24 px: file_archive, folder_documents, folder_downloads, registry_editor, settings, settings_apps, settings_gaming and store. Clipping follows the measured clearance: registry_editor at 20 px now touches the edge, and registry_editor and settings_gaming at 24 px now sit inside the margin. The other views are unchanged apart from their 16 px reference digests. The downloads arrow head was redrawn smooth on 2026-12-22.

22 December 2026 inspection (D06 T02 §17). 24 families were repaired so that their three drawings look like one icon. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. The changed families are listed in docs/quality/consistency.md.

23 December 2026 inspection (D06 T03 §1). One drawing of the folder for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. No view of this group changed.

23 December 2026 inspection (D06 T03 §2). One drawing of the monitor for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: computer, network, network_computer, resource_monitor, settings_personalization, system_information.

23 December 2026 inspection (D06 T03 §3). One drawing of the drive for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: drive_fixed, drive_network, drive_optical, drive_system.

23 December 2026 inspection (D06 T03 §6). One drawing of the USB stick for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: drive_removable.

23 December 2026 inspection (D06 T03 §5). One drawing of the window for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: control_panel, exe_default, terminal.

23 December 2026 inspection (D06 T03 §7). One drawing of the recycle bin for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: file_recovery.

23 December 2026 inspection (D06 T03 §8). One drawing of the gear for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: computer_management, services, windows_tools.

23 December 2026 inspection (D06 T03 §9). One drawing of the picture for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: file_image.

23 December 2026 inspection (D06 T03 §11). One drawing of the shield for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: security, settings_privacy_security.

23 December 2026 inspection (D06 T03 §4). One drawing of the page for every icon that shows it. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: dll_default, event_viewer, file_archive, file_audio, file_calendar, file_code, file_default, file_disk_image, file_document, file_email, file_font, file_image, file_package, file_pdf, file_video, text_file.

23 December 2026 inspection (D06 T03, repairs after the first review). The drives, pages, gears, windows and USB sticks now keep one shape at the small sizes too. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: computer_management, dll_default, drive_removable, drive_system, file_archive, file_default, file_email, file_image, services, terminal, text_file, windows_tools.

23 December 2026 inspection (D06 T03, repairs after the first review). The drives, pages, gears, windows and USB sticks now keep one shape at the small sizes too. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: computer_management, dll_default, drive_removable, drive_system, file_archive, file_default, file_image, services, terminal, text_file, windows_tools.

23 December 2026 inspection (D06 T03 §7, repair after the completion review). The green badge of File Recovery is back in its own place at 16 px, and its white ring now separates it from the bin only. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: file_recovery.

23 December 2026 inspection (D06 T03 §7, second repair after the completion review). The green badge of File Recovery and its white ring are the old ones again at 16 px, cut only where the canvas ends. I inspected each changed view at actual size and enlarged on #F3F3F3 and #202020. Changed here: file_recovery.

25 December 2026 inspection (D01 T01 §4). Every icon has a drawing of its own for 20 px, made from its 24 or its 16 px drawing by tools/snap.py or by hand, as design/twenty.json says. I inspected each 20 px view at actual size and enlarged on #F3F3F3 and #202020, beside its 24 px drawing, and read each note against it. The PNG files for 20, 40, 60 and 80 px are exported since then. Clipping follows the measured clearance. Notes that changed: file_archive, folder_downloads, user_folder.

Measurement SHA-256 `bf0f766c0ba704037a2b85ab4b448f87121af9655a872baef23bd62e13a92bd3`

Replay with `python3 tools/icon_quality.py system-24 --check --sheets "$scratch"`. View the four pages at native size. Each group shows 16, 20, 24 and 48 from left to right. I compared each name against the two outer references for identity, weight, spacing, edge definition, alignment, contrast, counter gaps and clipping on #F3F3F3 and #202020. The CSV binds both reference RGBA hashes and both measured views. Every exported PNG matched the fresh pixels. The two bin states differ at both sizes. Measured bounds, weight and per-ground greyscale differences use the definitions in [the 16 px record](system-16.md).

At 20 px weight ranged from 0.19577 to 0.80816. The lowest mean differences were 16.28 on light for file_default and 43.39 on dark for terminal. At 24 px weight ranged from 0.21232 to 0.76324. The lowest means were 14.92 for file_default on light and 40.77 for terminal on dark. Clearance ranged from 1 to 3. No view touches the edge of the canvas. The keyboard repeats the 16 px contrast deviation from the main drawing. At 24 px, (3,8) is grey 108 on a 219 deck, giving 111 levels of separation where white would give 36. At 20 px the keys are whole pixels too.

## Before and after

Use `git show REV:icons/src/NAME.24.svg | rsvg-convert -w SIZE -h SIZE` with the two revisions above, redirecting to separate scratch PNGs. Compare at native size on both grounds. The table gives the first twelve hex characters of each decoded RGBA SHA-256 before and after. Use `python3 -m pytest -q tests/test_icon_quality.py -k 'cover_one_pixel or caption_counters or disc_hub'` for the regressions. The stroke and both caption tests failed with the input drawings and passed with the corrections. Removing each hub subpath in a scratch copy also failed the four native hub checks. Optical centre alpha rose from 0 to 255. The disk image centre lost the light paper, dropping its minimum RGB component below 205 at both sizes.

| Drawing | 20 before | 20 after | 24 before | 24 after |
| --- | --- | --- | --- | --- |
| drive_optical | 4f946fa7bfef | 0e071693bbe6 | a4f6073d2d01 | 1822e32f7a88 |
| file_disk_image | 5493efe468f3 | d7a9aa43c2bf | e8d1b32c13e1 | 78cc24af60cf |
| live_captions | 372957803463 | 61c9b03445bd | d79f7acec0b4 | 5702d2321168 |

Both disc rims were only half a pixel at 24, fainter still at 20. The disc almost disappeared into the page, especially on light. Both sources now use two grid units for the rim and a four-unit hub radius. The hole shows the ground on the drive and the page on the disk image. The old caption arcs looked like two dots at 20 and nearly closed at 24. Filled Cs have a clear opening and separate bars at both sizes. The source drawings own these shapes. No shared generator exists here. The same stroke regression now checks both dedicated source grids.

The initial sheet run took 4.281 s. The corrected run including references and expanded bounds took 3.536 s. Archive `915bae4` checked in 3.418 s and measured again in 3.854 s with identical bytes. The section review records both hashes. Against fdd3139 only these three SVGs and matching PNGs changed in the asset trees, with exactly their six recomputed entries in `icons/color/SOURCES.sha256`. No 16 px, main, design, cursor, wallpaper or manifest change. All three corrections belong to Brand alone and are available in Git. Schema 1 contains cursors and wallpapers. Brand D03 T01 §2 owns three-way reconciliation. OS D08 T01 §12 owns resource mappings and §13 owns pack pull and consumer read-back. No repair requires operator action.

## OS bitmap comparison

I inspected all 26 shared names listed in [the 16 px ownership record](system-16.md#ownership) on both grounds at OS `7eb26f01cf220b3c5993ee3eefc18037f16b2625`. Extract `resources/icons/color/16` and `resources/icons/color/24` from that revision with git archive. The OS converter takes `resources/icons/src/NAME.svg`.

OS Makefile line 1195 packs the colour directory through `tools/irespack.c`. Its accepted names at line 76 match the kernel table at `src/kernel/icon_store.c:109`. Only computer, control_panel, dll_default, exe_default, file_default, folder_closed, folder_open, recycle_bin_empty, recycle_bin_full and text_file enter this path. For these ten the ascending sizes in `tools/irespack.c:96` and strict improvement in `src/kernel/icon_store.c:465` select 16 on a 20 px tie and 24 for 24. I compared those native selections alongside Brand 20 and 24 respectively, before any compositor scaling.

The packer skips drive_removable, drive_system, file_archive, file_explorer, file_image, folder_desktop, folder_documents, folder_downloads, folder_music, folder_pictures, folder_videos, network, settings, start, terminal and user_folder at line 158. These 16 lack delivery through icons.ires. I compared their stored 16 and 24 px PNGs only. OS D08 T01 §12 and §13 own mapping and delivery verification respectively. All 52 OS files differ from their same-size Brand counterparts.

On both grounds the 26 bitmap pairs kept their intended identities. The OS control panel uses rings in place of dots, the settings gear is lighter, the terminal has a heavier chevron, and the filled bin has finer scraps. The OS folders have smaller badges and its paper and monitor edges soften at 16. The empty and full bins stay distinct on dark and show less separation on light. The three repaired drawings have no counterpart in this set.

I also compared the two 24 px Start bitmaps on light and dark balanced taskbar previews. Following OS `docs/design/shell.md` lines 20 and 33, apply three successive Pillow BoxBlur(30) passes and 1.25 colour enhancement to each corresponding Silk wallpaper, crop (1155,1392,1405,1440), blend with #EEEEEE at 161/255 for light or #1C1C1C at 169/255 for dark, and paste the OS and Brand icons with alpha at (60,12) and (170,12). These previews approximate the frost without grain or edge effects. Both have alpha bounds [1,23) in each axis, preserving two grid units of padding. On light the cyan fold stands clear of the pale blue tint. On dark the deepest lower ribbon stays distinct and the central opening shows the backdrop.

## Brand observations

I reopened all four native sheets from the artwork at `5b0dd87` and compared every 20 and 24 px drawing to the two outer references on each background. I recorded edge and contrast differences per ground, assessed spacing, alignment, identity and optical weight against the references, and checked the live bounds against the expanded renders. The earlier free-text results alone did not determine those judgments.

The last two fields on each line report light and dark judgments respectively. In order they cover edges (clear or soft but readable after resampling), spacing (key details separate), contrast (visible or subtle but visible), identity (matches the named subject), optical weight (light, normal or bold within this family), alignment (centred or deliberately offset) and clipping (inside or confirmed edge contact without spill). Any failed aspect requires a pending verdict with a handoff. The check refuses unknown values, a false pass, and changes to the evidence. The independent reviewer must inspect all rows, compare them to the native sheets, and reject unfinished or contradictory descriptions even if someone synchronized all the records.

The independent [field notes](system-24-inspections.csv) are the record of the native inspection. They come from the original sheet observations, one decision per measured ground. Describe what the pixels show in your own words, such as “Red shutter remains distinct” or “Lens has no clipped edges”. Keep instructions, questions and scheduling outside the observation. Only a new native inspection and review can change those decisions. Never generate field notes from this report. Record a pending repair with the owner and disposition on both rows of that view. Each HTML comment below the list is a consistency check on the corresponding report cell. Refreshing it with `observation_digest` does not update the inspection record. The checker compares every result, description, assignment and measurement with that separate record. Human review determines whether a new description matches the pixels.

- camera | 20 px | light pass | Dark body frames blue glass | dark pass | Lens rim picks out the centre | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- camera | 24 px | light pass | Shutter block clears lens | dark pass | Tiny red dot offsets blue glass | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- cloud_files | 20 px | light pass | Low blue bank has two shoulders | dark pass | Light upper lobe stands out | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- cloud_files | 24 px | light pass | Raised centre keeps its curve | dark pass | Deep blue base holds a clean line | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- computer | 20 px | light pass | Pale foot visible below blue | dark pass | Screen edge separates from black | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- computer | 24 px | light pass | Stand stays centred | dark pass | Highlight runs across display | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- computer_management | 20 px | light pass | Cog clears the blue centre | dark pass | Steel teeth break monitor edge | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- computer_management | 24 px | light pass | Gear hole remains open | dark pass | Flared teeth stay apart at the corner | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- control_panel | 20 px | light pass | Staggered blue handles read | dark pass | Pale plate separates rows | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- control_panel | 24 px | light pass | Three stops sit on distinct rails | dark pass | Blue stops pop against panel | light clear separate subtle-visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_camera | 20 px | light pass | Dark head surrounds blue | dark pass | Blue iris picks out lens | light clear separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- device_camera | 24 px | light pass | Lens centred above pedestal | dark pass | Bright foot marks the base | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_generic | 20 px | light pass | Silver tip above blue body | dark pass | Light slot crosses body | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- device_generic | 24 px | light pass | Two plug holes distinct | dark pass | Bright plug reads above blue | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_keyboard | 20 px | light pass | Dark matrix softer but visible | dark pass | Bar remains darker than deck | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- device_keyboard | 24 px | light pass | Dark dots retain light gaps | dark pass | Space key stays continuous | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_manager | 20 px | light pass | Square chip clears most of screen | dark pass | Bright core survives dark surround | light soft-readable separate visible matches normal offset inside | dark soft-readable separate subtle-visible matches normal offset inside
- device_manager | 24 px | light pass | Pins spaced around chip | dark pass | Cyan centre framed by pins | light clear separate visible matches normal offset inside | dark clear separate subtle-visible matches normal offset inside
- device_mouse | 20 px | light pass | Cable curves above pale shell | dark pass | Wheel marks the upper centre | light soft-readable separate subtle-visible matches light centred inside | dark soft-readable separate visible matches light centred inside
- device_mouse | 24 px | light pass | Dark lead keeps its bend | dark pass | Silver sides flank blue wheel | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- device_printer | 20 px | light pass | Blue line separates lower page | dark pass | Paper stands proud of case | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- device_printer | 24 px | light pass | Two rules on output remain split | dark pass | Green lamp clear of sheet | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_scanner | 20 px | light pass | Lid edge above blue slit | dark pass | Bright horizontal stack reads | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- device_scanner | 24 px | light pass | Pale lid outlined at top | dark pass | Cyan strip clear of bottom edge | light clear separate subtle-visible matches normal centred inside | dark clear separate visible matches normal centred inside
- device_speakers | 20 px | light pass | Two cones in slim case | dark pass | Small upper highlight visible | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- device_speakers | 24 px | light pass | Lower cone has nested rings | dark pass | Grey edge traces both sides | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- disk_management | 20 px | light pass | Three colours across the drive | dark pass | Green partition keeps width | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- disk_management | 24 px | light pass | Purple separates green from blue | dark pass | Dark slot below coloured blocks | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- dll_default | 20 px | light pass | Gear cuts into bright paper | dark pass | Light hole centred in gear | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- dll_default | 24 px | light pass | Cog teeth clear of fold | dark pass | White sheet frames grey teeth | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- drive_fixed | 20 px | light pass | Slot follows lower edge | dark pass | Grey case separate from ground | light soft-readable separate subtle-visible matches light centred inside | dark soft-readable separate visible matches light centred inside
- drive_fixed | 24 px | light pass | Green lamp sits apart | dark pass | Grey slot reads on pale face | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- drive_network | 20 px | light pass | Three blue nodes below drive | dark pass | Nodes stay separate | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- drive_network | 24 px | light pass | Stem meets rail centrally | dark pass | Blue dots visible below slot | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- drive_optical | 20 px | light pass | Stronger arc above case | dark pass | Hub shows ground through ring | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- drive_optical | 24 px | light pass | One-pixel rim clear on white | dark pass | Open centre contrasts with silver | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- drive_removable | 20 px | light pass | Silver contacts face right | dark pass | Blue stick remains horizontal | light soft-readable separate visible matches light centred inside | dark soft-readable separate visible matches light centred inside
- drive_removable | 24 px | light pass | Blue body meets the metal plug | dark pass | Two square contacts read on plug | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- drive_system | 20 px | light pass | Blue badge at the left above the slot | dark pass | Green lamp clear at right | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- drive_system | 24 px | light pass | Blue badge keeps its open centre | dark pass | Badge sits above the slot | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- event_viewer | 20 px | light pass | Warning triangle clears dots | dark pass | Yellow base anchors list | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- event_viewer | 24 px | light pass | Exclamation stem visible | dark pass | Orange warning clear of blue bullets | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- exe_default | 20 px | light pass | Blue left pane twice as tall as wide | dark pass | White panel divided into rows | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- exe_default | 24 px | light pass | Title stripe clears blue pane | dark pass | Grey lines separate on white | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_archive | 20 px | light pass | Zipper contrasts with gold page | dark pass | Gold outline holds the page | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_archive | 24 px | light pass | Alternating teeth stay aligned | dark pass | Pale page matches the main | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_audio | 20 px | light pass | Single note keeps purple flag | dark pass | Stem distinct against paper | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_audio | 24 px | light pass | Note head separated from fold | dark pass | Purple curve clear on white | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_calendar | 20 px | light pass | Blue header above grid | dark pass | Rows of dates discernible | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_calendar | 24 px | light pass | Calendar sits inside page | dark pass | White margin surrounds blue header | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_code | 20 px | light pass | Slash sits between brackets | dark pass | Blue angles stay open | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_code | 24 px | light pass | Left and right chevrons clear | dark pass | Slash descends between separate arms | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_default | 20 px | light pass | Light edge faint but continuous | dark pass | Blank centre and fold clear | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_default | 24 px | light pass | Grey border defines empty page | dark pass | Upper fold breaks white outline | light clear separate subtle-visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_disk_image | 20 px | light pass | Hub lighter than ring | dark pass | Grey disc stands off page | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_disk_image | 24 px | light pass | Outer edge clears page margin | dark pass | Open hub distinct from silver field | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_document | 20 px | light pass | Blue rules below short heading | dark pass | Lower lines separated | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_document | 24 px | light pass | Wide strokes keep white gaps | dark pass | Last line stops short | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_email | 20 px | light pass | Blue flap points down | dark pass | Pale rectangle inside page | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_email | 24 px | light pass | Envelope corners remain square | dark pass | Dark tip clear of bottom | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_explorer | 20 px | light pass | Blue band below gold | dark pass | Paper line separates tab | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- file_explorer | 24 px | light pass | Blue base spans front | dark pass | Gold silhouette clear above stripe | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- file_font | 20 px | light pass | A keeps small pale aperture | dark pass | Legs diverge clearly | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_font | 24 px | light pass | Counter open over crossbar | dark pass | Blue feet sit above page edge | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_image | 20 px | light pass | Green hills on cyan field | dark pass | White frame surrounds scene | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_image | 24 px | light pass | Sun above two hills | dark pass | Blue sky clear below fold | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_package | 20 px | light pass | Green arrow above tan box | dark pass | Box faces differ in shade | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_package | 24 px | light pass | Arrow centred over seam | dark pass | Tan parcel stands off page | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_pdf | 20 px | light pass | Red sash retains white letter shapes | dark pass | White strokes legible in red | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_pdf | 24 px | light pass | Letter openings survive | dark pass | Band clear of paper fold | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- file_recovery | 20 px | light pass | Green badge with white arrow overlaps bin foot | dark pass | Bin mouth clear of badge | light soft-readable separate subtle-visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- file_recovery | 24 px | light pass | Round badge has white arrow | dark pass | Rim and lower edge distinct | light clear separate subtle-visible matches normal offset inside | dark clear separate visible matches normal offset inside
- file_video | 20 px | light pass | White wedge in blue | dark pass | Blue inset below page fold | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- file_video | 24 px | light pass | Point faces right with clear space | dark pass | Wedge separates from white frame | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- folder_closed | 20 px | light pass | Tab and paper strip visible | dark pass | Unmarked gold face continuous | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_closed | 24 px | light pass | Flat upper front edge crisp | dark pass | White line separates flap | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_desktop | 20 px | light pass | Blue display above short stand | dark pass | Inset clear of corners | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_desktop | 24 px | light pass | Screen centred below tab | dark pass | Foot visible on gold | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_documents | 20 px | light pass | Wider page shows folded corner | dark pass | Two lines on the blue page | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_documents | 24 px | light pass | Folded corner on wider page | dark pass | Blue page stays clear of gold edge | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_downloads | 20 px | light pass | Arrow points at the base line | dark pass | Blue shaft clear on gold | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_downloads | 24 px | light pass | Wide head above tray line | dark pass | Shaft stays centred above tray | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_libraries | 20 px | light pass | Blue and purple spines spaced | dark pass | Orange spine tilts left at the top | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_libraries | 24 px | light pass | Tall books bounded by gold | dark pass | Separate spine tops visible | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_music | 20 px | light pass | Single note has blue foot | dark pass | Flag projects right | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_music | 24 px | light pass | Note head stays above base | dark pass | Blue curve distinct on yellow | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_open | 20 px | light pass | Flap ends before the edge | dark pass | Sloping edge clear on right | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- folder_open | 24 px | light pass | Flap keeps one clear pixel | dark pass | Pale sheet above angled flap | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- folder_pictures | 20 px | light pass | Pale peaks inside blue inset | dark pass | Gold border visible | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_pictures | 24 px | light pass | White mountain points distinct | dark pass | Blue field separates peaks from paper | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_screenshots | 20 px | light pass | Fine corners keep centre open | dark pass | Four breaks around frame | light soft-readable separate subtle-visible matches bold centred inside | dark soft-readable separate subtle-visible matches bold centred inside
- folder_screenshots | 24 px | light pass | Blue corner arms evenly spaced | dark pass | Gold gaps interrupt capture frame | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- folder_videos | 20 px | light pass | Wedge remains white on blue | dark pass | Gold border around badge | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- folder_videos | 24 px | light pass | Play triangle stays inside inset | dark pass | Bright tip points right | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- gallery | 20 px | light pass | Pale back print offset left | dark pass | Green ridge defines front print | light soft-readable separate subtle-visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- gallery | 24 px | light pass | Blue sky above hill | dark pass | Rear frame distinct above front | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- home | 20 px | light pass | Roof overhang visible | dark pass | Blue doorway marks base | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- home | 24 px | light pass | Roof apex aligns with door | dark pass | Pale walls flank doorway | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- installer | 20 px | light pass | Green arrow over box | dark pass | Blue corner badge distinct | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- installer | 24 px | light pass | Badge clears upper face | dark pass | Arrow lands above brown seam | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- live_captions | 20 px | light pass | Both letters open right | dark pass | Two caption lines stay apart | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- live_captions | 24 px | light pass | Twin Cs have clear gutter | dark pass | Dark stems remain distinct on gold | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- narrator | 20 px | light pass | Blue curves beyond page | dark pass | Sound arcs stay separate | light soft-readable separate visible matches light offset inside | dark soft-readable separate subtle-visible matches light offset inside
- narrator | 24 px | light pass | Page rules have equal gaps | dark pass | Two blue arcs clear right margin | light clear separate visible matches light offset inside | dark clear separate visible matches light offset inside
- network | 20 px | light pass | Three nodes below screen | dark pass | Grey bus links blue dots | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- network | 24 px | light pass | Rail centred on monitor | dark pass | Nodes clear of display | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- network_computer | 20 px | light pass | Single node centred under stand | dark pass | Short link under stand | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- network_computer | 24 px | light pass | Blue endpoint clear of foot | dark pass | Silver neck above link | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- network_share | 20 px | light pass | Folder stands above rail | dark pass | Blue endpoints stay distinct | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- network_share | 24 px | light pass | Three nodes aligned | dark pass | Folder keeps the main proportions | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- obbrowse | 20 px | light pass | Fork contrasts with gold | dark pass | Branch visible below tab | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- obbrowse | 24 px | light pass | Connected blue nodes stay apart | dark pass | Separate endpoints sit inside front | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- optimize_drives | 20 px | light pass | Blue stripes above drive slot | dark pass | Pale margin frames row | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- optimize_drives | 24 px | light pass | Fine vertical gaps remain | dark pass | Green lamp apart from bars | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- recycle_bin_empty | 20 px | light pass | Clean pale interior | dark pass | Dark oval rim above taper | light clear separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- recycle_bin_empty | 24 px | light pass | Smooth front without scraps | dark pass | Pale side walls separate from ground | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- recycle_bin_full | 20 px | light pass | White scraps interrupt blue | dark pass | Paper shows below rim | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- recycle_bin_full | 24 px | light pass | Faceted scraps fill middle | dark pass | Bright contents distinguish full state | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- registry_editor | 20 px | light pass | Two loose cubes separate | dark pass | Top faces brightest | light soft-readable separate visible matches normal offset inside | dark soft-readable separate subtle-visible matches normal offset inside
- registry_editor | 24 px | light pass | Both small cubes stand clear | dark pass | Left faces darkest as in main | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- resource_monitor | 20 px | light pass | Coloured traces cross in dark panel | dark pass | Frame faint but continuous | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- resource_monitor | 24 px | light pass | Two traces remain distinct | dark pass | Pale foot visible below graph | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- security | 20 px | light pass | Shield retains pointed base | dark pass | Green circle holds white check | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- security | 24 px | light pass | Badge clears left flank | dark pass | White tick separates from green | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- services | 20 px | light pass | Cog at end of list | dark pass | Coloured bullets spaced | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- services | 24 px | light pass | Flared gear teeth clear right edge | dark pass | Dark gear contrasts with rows | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- settings | 20 px | light pass | Gap rings the blue hub | dark pass | Dark gap rings the hub | light clear separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- settings | 24 px | light pass | Teeth follow the main outline | dark pass | Hub stays round | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- settings_accessibility | 20 px | light pass | Open arms read across disc | dark pass | White legs visibly split | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- settings_accessibility | 24 px | light pass | Head separates from arms | dark pass | Hands clear of blue edge | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- settings_accounts | 20 px | light pass | Round head above shoulders | dark pass | Gap beneath chin visible | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- settings_accounts | 24 px | light pass | Shoulders curve evenly | dark pass | Blue shape rests on flat base | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- settings_apps | 20 px | light pass | Three rows evenly spaced | dark pass | White panel separates rows | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- settings_apps | 24 px | light pass | Each row has two grey lines | dark pass | No square flush on the frame | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- settings_devices | 20 px | light pass | Pads and mouse apart | dark pass | Pale mouse separates at right | light soft-readable separate visible matches light offset inside | dark soft-readable separate subtle-visible matches light offset inside
- settings_devices | 24 px | light pass | Band joins both pads | dark pass | Blue wheel visible beside headset | light clear separate visible matches light offset inside | dark clear separate visible matches light offset inside
- settings_gaming | 20 px | light pass | Buttons spaced on dark pad | dark pass | Cross visible on left | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- settings_gaming | 24 px | light pass | Grips curve inside margin | dark pass | Colour dots remain distinct | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- settings_network | 20 px | light pass | Two bold arcs above dot | dark pass | Lower arc clear of dot | light soft-readable separate visible matches light centred inside | dark soft-readable separate visible matches light centred inside
- settings_network | 24 px | light pass | Two arcs keep their gap | dark pass | Blue dot sits centrally below | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- settings_personalization | 20 px | light pass | Gold brush clears monitor edge | dark pass | Pink landscape visible | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- settings_personalization | 24 px | light pass | Brush tip meets screen | dark pass | Stand clear beneath blue frame | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- settings_privacy_security | 20 px | light pass | White tick centred on blue | dark pass | Shield point visible | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- settings_privacy_security | 24 px | light pass | Long arm rises right | dark pass | Check clears rim | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- settings_system | 20 px | light pass | Hill curves inside display | dark pass | Foot visible below bezel | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- settings_system | 24 px | light pass | Blue arch fills lower half | dark pass | Light neck aligned with stand | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- settings_time_language | 20 px | light pass | Purple letter tile below clock | dark pass | Dark hands remain clear | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- settings_time_language | 24 px | light pass | Clock hands point up and down-right | dark pass | White A separates from dial | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- settings_update | 20 px | light pass | Bold arcs around open centre | dark pass | Arrowheads face opposite ways | light soft-readable separate visible matches light centred inside | dark soft-readable separate visible matches light centred inside
- settings_update | 24 px | light pass | Heads wider than the arcs | dark pass | Two blue arcs remain distinct | light clear separate visible matches light centred inside | dark clear separate visible matches light centred inside
- snapshot_manager | 20 px | light pass | Layer edges above drive | dark pass | Blue diamond separates levels | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- snapshot_manager | 24 px | light pass | Stack centred over case | dark pass | Slot visible beneath layers | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- start | 20 px | light pass | Top cyan ribbon distinct | dark pass | Dark central opening visible | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- start | 24 px | light pass | Four folded bands meet cleanly | dark pass | Blue lower band clears ground | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- store | 20 px | light pass | Bag handle remains open | dark pass | Light handle shows on dark | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- store | 24 px | light pass | Curved handle clears logo | dark pass | Light handle loop visible on dark | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- system_information | 20 px | light pass | Info badge offset right | dark pass | White stem legible | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- system_information | 24 px | light pass | Badge clears stand | dark pass | Light dot above stem | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- task_manager | 20 px | light pass | Green trace crosses pale field | dark pass | Header visible above chart | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- task_manager | 24 px | light pass | Peaks stay below header | dark pass | Green graph has white margins | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- task_scheduler | 20 px | light pass | Clock overlaps upper right | dark pass | Short rules below clock | light soft-readable separate visible matches normal offset inside | dark soft-readable separate visible matches normal offset inside
- task_scheduler | 24 px | light pass | Hands distinct inside dial | dark pass | Blue bullets clear of badge | light clear separate visible matches normal offset inside | dark clear separate visible matches normal offset inside
- terminal | 20 px | light pass | Teal prompt stays open | dark pass | Thin frame encloses prompt | light soft-readable separate visible matches normal centred inside | dark soft-readable separate subtle-visible matches normal centred inside
- terminal | 24 px | light pass | Rounded corners at the title band | dark pass | Cyan elements stay separate | light clear separate visible matches normal centred inside | dark clear separate subtle-visible matches normal centred inside
- text_file | 20 px | light pass | Short grey rules retain gaps | dark pass | Fold visible above lines | light soft-readable separate subtle-visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- text_file | 24 px | light pass | Alternating rule lengths crisp | dark pass | White margin below last line | light clear separate subtle-visible matches normal centred inside | dark clear separate visible matches normal centred inside
- user_avatar_default | 20 px | light pass | Blue head inside pale circle | dark pass | Shoulders follow lower arc | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- user_avatar_default | 24 px | light pass | Head gap distinct | dark pass | Blue bust framed by light disc | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- user_folder | 20 px | light pass | Head and shoulders sit below paper | dark pass | Gold space above head | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- user_folder | 24 px | light pass | Head remains apart from body | dark pass | Shoulders clear bottom edge | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- voice_access | 20 px | light pass | White capsule inside disc | dark pass | Cradle visible at base | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- voice_access | 24 px | light pass | Stem clear below microphone | dark pass | Blue gap separates cradle sides | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside
- widgets | 20 px | light pass | Tall blue tile at left | dark pass | Green and purple tiles split | light soft-readable separate visible matches normal centred inside | dark soft-readable separate visible matches normal centred inside
- widgets | 24 px | light pass | Yellow spot distinct in blue | dark pass | Right stack clears tall tile | light clear separate visible matches normal centred inside | dark clear separate visible matches normal centred inside
- windows_tools | 20 px | light pass | Dark wrench against yellow | dark pass | Gear beside handle | light soft-readable separate visible matches bold centred inside | dark soft-readable separate visible matches bold centred inside
- windows_tools | 24 px | light pass | Jaw stays open above shaft | dark pass | Flared gear teeth clear of wrench | light clear separate visible matches bold centred inside | dark clear separate visible matches bold centred inside


Registry Editor, 2026-12-13. Removing unsupported gradient fallbacks changed only the resolved source digest. I checked the stepped cubes on both backgrounds. The pixel hashes, measurements and previous visual judgments match the original records.
<!-- inspected camera 20 light 776ceb22d99b4db2a6ca3df09c83c02063e7b2900cad36bfc31881962ddec36c -->
<!-- inspected camera 20 dark 53e9027dfc640b9ed726d0da10aa98cfde702376c50c46b6e2c698155335e36f -->
<!-- inspected camera 24 light 0682aae50820988217426003c9fa0be2a89f158c00a7876e60db11f804562480 -->
<!-- inspected camera 24 dark cb76c65ffa6f84117ee022edfe99b06e0bcd2f8d82562ff24a7517ce7a9f78cc -->
<!-- inspected cloud_files 20 light aae3a74ec5301742a07f7309081ae2a4b673c84a2ed482448eb9df7ede1c46ed -->
<!-- inspected cloud_files 20 dark 1082888eea1c40859440dce61e07af0cb04eabe29f6691295b44597d4328409d -->
<!-- inspected cloud_files 24 light 7f6c3b3e07f928262f0de55e8d62cfc2d68dbd27fc367b2244936e046fe6201e -->
<!-- inspected cloud_files 24 dark 77989434f826d0bddac7f01bd33689a247d948e731bde2761cdc3fd4d61a2993 -->
<!-- inspected computer 20 light 306269478279058a2455aaa884c4a7da8a3cbfe6743fc023fcf48fcc7be58422 -->
<!-- inspected computer 20 dark 88b971fef7c9aed3ac6434d228c6cf76c17c1dac6ead38f3218fda841761d2a0 -->
<!-- inspected computer 24 light d52973ca215b9820aa9204a69164fc3a9921bc69953bf65e437a2be0b91d6317 -->
<!-- inspected computer 24 dark 538d427376fec90d190a30033d8e68986724099ed2d2366678ebe479be7bdd47 -->
<!-- inspected computer_management 20 light edef09f7cc5dca544fb007a859281e1a834cebf24b68384e27e0e970bb9723eb -->
<!-- inspected computer_management 20 dark feb5309b768fce5a7dc0096159267cd10b8f8f6708b635dfc8cdb4d471c2c9e6 -->
<!-- inspected computer_management 24 light 9f84f7073567f0eadc6baae754f8fb358904b46db7f8d6442359d40366b24fea -->
<!-- inspected computer_management 24 dark 14dd31fe76221ece8de25b334a2773a51be105dda09b49684950adbabfdc5370 -->
<!-- inspected control_panel 20 light 5d48a7972a5fdac73daf0d940c729679aedadaacd09b356915d8f0757d416c4d -->
<!-- inspected control_panel 20 dark 98d8686ce4354a1b4ec2d950f1bb42cc7f1e5c550d37c48e10a33345a33981e1 -->
<!-- inspected control_panel 24 light 539727b49fbe42b71bfc2178db2994d21b0caf790a6f27f49af379078bbf8249 -->
<!-- inspected control_panel 24 dark 6ef30c4733bf0a8f85e729a102081dc87efe308b23ec1fed31c8271dbdf7ecac -->
<!-- inspected device_camera 20 light 651a78243927b7f65bc44cf69cb335723c08ae61eed7460ddf873d368b787154 -->
<!-- inspected device_camera 20 dark f8b6ffc6bfef23a3c3654b9d91fc69ddaf8f9a92bc7cc6dd4281a0e2d0d9287d -->
<!-- inspected device_camera 24 light d51a3969e8c9e6b655eecc2dfde0e44f0b390f82896b735baee456458baa1a72 -->
<!-- inspected device_camera 24 dark e4b6f4958330a73743199773a70b93e85272383bf121668029435106184f3b59 -->
<!-- inspected device_generic 20 light 2eb9621c6f95c627e982e42e379a0a8c56f0d174a1b89a850709e28b845309e4 -->
<!-- inspected device_generic 20 dark 87d1378e3d36992b24a792e04590e414a7a779381a761c8cebbb05feac96ee9b -->
<!-- inspected device_generic 24 light 9b0b21b80d33b6c8b61913b8cfe1b9785c04845e3f5e36e976e906d3a0d4671c -->
<!-- inspected device_generic 24 dark 2273754224e20f0d5e111bcaeee790c7400a1623c898a05aa65a887e705da5b2 -->
<!-- inspected device_keyboard 20 light 6003772f17f6a2a738a6e93d184f8d0d30ea366204d227f7587ce5780e0512d0 -->
<!-- inspected device_keyboard 20 dark 30554659edab9b2c447bad729576317e65a81a0df266701d74ec28f868a9ceed -->
<!-- inspected device_keyboard 24 light 8d5fabeb18fc27e2e6e1382ad13f51d56467207e3f48071e8dc4686479b1e77b -->
<!-- inspected device_keyboard 24 dark 08e52a0dd17ecc434081007105f4e62807c38c4e2117aa15e6ffab3d79c7a718 -->
<!-- inspected device_manager 20 light bce9e60fcd24772695647d60adfa6ae0e0ec1ad4356a923f621c63333f8f90e2 -->
<!-- inspected device_manager 20 dark 978e5fd9453ab00fd0a6f5e68f88f4dd48bdfc2a309b5a5f1aebc0953b0a43d2 -->
<!-- inspected device_manager 24 light 0df09f8e1c0be3b329ce9beb3fc840fa4b221d7cb0c2eb99b62451eb18374b29 -->
<!-- inspected device_manager 24 dark db10e7e35a965c062ae24030dee4a7ec871a1046bf2160c865dd493c4f441d02 -->
<!-- inspected device_mouse 20 light e502360b97717be57c9578bfc2f7cb4ea1bede7df3bc6156eac0ab0802254097 -->
<!-- inspected device_mouse 20 dark 3bc942dedb2a0117ab2590d725ce42c618c6fdc4001e3b81e79ef54856fe9216 -->
<!-- inspected device_mouse 24 light a24e23f3115039e9d29413cc9f089f3bb3f3f7754011b9d7cce06f10a30138bb -->
<!-- inspected device_mouse 24 dark 0aa4520cf4eb72d10c4dec8d662b249dace5ca3b579519e20747d4e46b24d79c -->
<!-- inspected device_printer 20 light 217993789df174a3f24708e8878d192b9a6066aea3dca2c90937e2b6803661f2 -->
<!-- inspected device_printer 20 dark 41c11f495061041dacd47d8b6f374d31134cdd44d46ba442083aa66d7817c166 -->
<!-- inspected device_printer 24 light a5745f69465730629e08b4d280c229961a9ff777aaa1ada8090687eabfc6c526 -->
<!-- inspected device_printer 24 dark f4c3cfd8d50d175520310525475a32ded02290b9ed5697a0a955e2d4be65c8ff -->
<!-- inspected device_scanner 20 light d6253fa9124062fb1f280b5bfdeed51735a38ce99a63e32704e4a1d4aeedae34 -->
<!-- inspected device_scanner 20 dark 144aa118d0cab87382842159d1ec0423ca5f0c37a6fd85183b562c8f205aa0de -->
<!-- inspected device_scanner 24 light 796c426f3351a81681893cf751711e5f5b1b4767aafa898d726a582dd7eeb8e9 -->
<!-- inspected device_scanner 24 dark aa473c4dbdd0ecb97f473508fd24ee4321d6ef70d5ef9e709236a34db820a97c -->
<!-- inspected device_speakers 20 light 92ed0d2a3df0b7e30388b5085c7b8a796fbe32e618e9c8d4c8d4fd90490ec139 -->
<!-- inspected device_speakers 20 dark c927c3e8faf040d630e29c4138771569e5a777475cd6d5005f9c8fc77f0ce7d1 -->
<!-- inspected device_speakers 24 light 1ff0986c43ddd14606d5584c09178e878e7c4b1d9f683ec2baf765c239b5ecd9 -->
<!-- inspected device_speakers 24 dark 7f904dacd5d4e62a0951bc3b5bbe0b73ddd7690464b8b129e13b2f4a289afc55 -->
<!-- inspected disk_management 20 light 2b436fd406603594afdc5f5d93584b77ec7c784f3f5780ff6ef85434a8f405db -->
<!-- inspected disk_management 20 dark 2e11a3abad8e87800dac99c3f8e7ec90cf2587df85120e294928936f0d6e0d9a -->
<!-- inspected disk_management 24 light b6a37f99043c4d94e866ea2706e84c11c940d77b073493ad61badc324604dc13 -->
<!-- inspected disk_management 24 dark 661ea542dccfa41663bc977d5272581722e76d3b460383658f6f958e2ed76638 -->
<!-- inspected dll_default 20 light c028101c667df68a55322a7b3c2a680f4e85f987aa444009bf923d1d5c9f5a88 -->
<!-- inspected dll_default 20 dark 2cce95034d0b4741d5943550d076bc6c2b87b874ed98519e3b1e438426e0a862 -->
<!-- inspected dll_default 24 light e6477598a6b941cf2cc537092e59d2688bad88ed24a481bcbca4fe3c44c9bdaa -->
<!-- inspected dll_default 24 dark 8d2d4916c2e3e99bb29f624a625d447e819d0ad5305b78b3fc727e325e01fa53 -->
<!-- inspected drive_fixed 20 light d33457e5b42cd2e4928c65349503ff7a5be3fb46de1000f6335d792f97288e97 -->
<!-- inspected drive_fixed 20 dark f729f1269f2f96068e58088a5b7f993a02cee774cbf49eaf509a8bd71f13c2d9 -->
<!-- inspected drive_fixed 24 light 79cc65033b2ebea6fdc9092d464bf0878c460cfd08e12eebcc44776cde127810 -->
<!-- inspected drive_fixed 24 dark cd5e170b0c5443264a039124e7377017ac8a249c3b4b9291febe6b55e5085e1a -->
<!-- inspected drive_network 20 light 1609ac8ca6d08e43c8050cb17572b83bf62b7f5d9870db4190f0a02976cd880e -->
<!-- inspected drive_network 20 dark 404582622928fbe8766cad3e30de1c9acada8d181815c1f172e9824f06ed1628 -->
<!-- inspected drive_network 24 light 7eb6a2ab5c8c9ec3a88d4970e027620f5ebaf14466affa4b39610847a1e09cd4 -->
<!-- inspected drive_network 24 dark b1b37829fb185b6c13daf0388f7a343302dbb713f344d43e932ce4f2a107e4dd -->
<!-- inspected drive_optical 20 light f4de98a4fd222e90833dcbdc8c18b5fca0fe334e6b5d11050c6661b68859464e -->
<!-- inspected drive_optical 20 dark e968bd835923771dfa9e0790abc7f62da514d9e73d5514bbffff006ac407c17e -->
<!-- inspected drive_optical 24 light 4e0ac0b4015d8b49df20170f5c809f321528b30d536688f0ac56985c442174ac -->
<!-- inspected drive_optical 24 dark efbaaffeb3715c34f6b9456a76c2d97e7d7f4bd11b9f5780622a2e5af919a48e -->
<!-- inspected drive_removable 20 light 690b23e16271ca30cadcd4ad536bd68b6dca630f323e47383a6bece9c97745f5 -->
<!-- inspected drive_removable 20 dark 3ed276bdd5e50fca588d6539f05eb4add4407f37e56d1e856befe9a11ae7a790 -->
<!-- inspected drive_removable 24 light db7c71a40d5b93e792d8309093c48fd6cc2d22c5e54fea986f9ce762a0be552d -->
<!-- inspected drive_removable 24 dark 0581cc8d76c5a6044d8b04eee56b954c64a3bcb394055fc14b19897bdc58f792 -->
<!-- inspected drive_system 20 light a11ab0728ef3875e1d3ca4164428812cc400cfdb50ed95e53e1970ce7a976bb4 -->
<!-- inspected drive_system 20 dark be0697b0ceaf20724f3a8742d816ef14b266a7ed58e07ec9165c1257d1228d42 -->
<!-- inspected drive_system 24 light 246629e0967c1180c0ce8248568761a2d8b43c1dbb49def060ecb7dfa1c35638 -->
<!-- inspected drive_system 24 dark b5ae73e9ffa0dfcafa41edd5eb2a6bfc9b1049fcb6df876b1e88591152086b2e -->
<!-- inspected event_viewer 20 light 5bf168b9bbfb81c922a5ea1e6e52776ad5d1df8d9753f15ca886175c23c2c34c -->
<!-- inspected event_viewer 20 dark 84450f98610af901c85a6da3ad777100b33778a953fe236bcdd3830b498ccf91 -->
<!-- inspected event_viewer 24 light e75a72462f3f8275a3c5ea90880936faf98c8ffb697a99221d5e342f77d76772 -->
<!-- inspected event_viewer 24 dark 90fa9a3d253b6090c39ea5e2a0e29ed8fb4678792902994ae7864ebece5b723e -->
<!-- inspected exe_default 20 light 992de22eca2cf862efa6dd85f466c64094082a9945ff2058a45617e1db3b320d -->
<!-- inspected exe_default 20 dark cb702f7926595d26d07e359c7ffff3adcdabb129b5ae8b84b0500cf1805ef93a -->
<!-- inspected exe_default 24 light 485073373efd36eeb536cf7e51f51e10c8a66611d4f70273b5b855cdcdf8fd6d -->
<!-- inspected exe_default 24 dark e74d242a0fc6e470094c8c1b1f62635b0fe00aaed80b80485f3179fe1b833cf9 -->
<!-- inspected file_archive 20 light fd3450cd0ee93f1594ce3ccd19c317ce32b774fca9a878ff514c00cf4c18dfc1 -->
<!-- inspected file_archive 20 dark e0b2e8b5bd1cba7c247f86a7a752b9aff50ea453c715fbda8d3d75bd0360d59b -->
<!-- inspected file_archive 24 light 225cc2d32fbaab76d369bf6027861299ee6f5871e37b0e1db0e1e02fc4d22310 -->
<!-- inspected file_archive 24 dark 146cd8b0552414092c3ed031be98cc121e7d491a4ab596f2863a57f30d0e5d5b -->
<!-- inspected file_audio 20 light 2ecca0cb9d7520df057c7b4665e22ec25e62be7887ca92bfd2853bb1ede89eef -->
<!-- inspected file_audio 20 dark 6c04fcb7e244ba47d67530aa7dd19f93017d04983a69ef3ff92b2962a0e2c7c3 -->
<!-- inspected file_audio 24 light 1e477f209899f586147e5488d6dc605306a0975fd868c578dcd58973eb4955bc -->
<!-- inspected file_audio 24 dark 24eaf6b2ef4cbbea6ddbcc8f18664274a24e06455f7d8e4bc6727ae674ff314b -->
<!-- inspected file_calendar 20 light e0c96ee5253d59dbb953d7fb54d3358f516170ed837e288303cd7c9df6346eee -->
<!-- inspected file_calendar 20 dark ef979a975b61a06c24f83d7a3a5f2350dc36dd8d25165fba87e9b8704d62f208 -->
<!-- inspected file_calendar 24 light ada213a9f139b6658903ca7094a87a8116c6e95b35ced2c227b45866864b8a5a -->
<!-- inspected file_calendar 24 dark 4061ff208faa4a43629dde0402e49483528d3618abc2070b295bf78cd8cf0522 -->
<!-- inspected file_code 20 light 69b7bfb28c69ee45445ff461c8ce5d512eab806e55d390283099d29082655e74 -->
<!-- inspected file_code 20 dark 61feabca8121c06a6fda0df071c41b29a76bde8f5f772bbc49f2e9a14c270e07 -->
<!-- inspected file_code 24 light 229453a500f846eb5b713c1e1f8c1cf706f0a011ea1aa6cf8e31288f4abf4ac0 -->
<!-- inspected file_code 24 dark a83d1be616cbf174eeb19355cc55d4db562cc3a6f88e7092b4eaa1e26ead6bb0 -->
<!-- inspected file_default 20 light d44666ce23cbfe98271a5f74db49d4c04d7a5aac6988addd2311ffa083addbed -->
<!-- inspected file_default 20 dark a45c88c5f50d6ac493b26b634d15867e29f5ff7c803de64dbddd9089ac3dd7ea -->
<!-- inspected file_default 24 light ca51810789e0e25eec8ea452f479065097867eb9a20175a24d27abc8f7e7b34b -->
<!-- inspected file_default 24 dark 737717603f9e608409425e50f4a38c8b36dabd26eba20620fdf8fbe4e9186677 -->
<!-- inspected file_disk_image 20 light d6a48ca1bb0bc347462d6d223031262205b68ee73b76301935e14784cbcfbd6b -->
<!-- inspected file_disk_image 20 dark d428cc99e04ed3cd5040763c4a7d794c58567c982f3ed5ccb54d50ab02ec4dcd -->
<!-- inspected file_disk_image 24 light 59f0b066fd3ad61f64ba2d1bb7351a5bed5daec78408cbd4f90305a9f75fef52 -->
<!-- inspected file_disk_image 24 dark 8b376f9fd301a86f486c4a7f666957a096457a1bfbcdf20c02080193e141031a -->
<!-- inspected file_document 20 light 0e0ae2dce5f5b98216c2a12cc430aec5d20c204aff43e38f33e557a522091333 -->
<!-- inspected file_document 20 dark 8f12c12de074eadf02b6d5947dbdb3773a1d99f1ab26b253840f4355962bc3ba -->
<!-- inspected file_document 24 light 053b271c9025a2543387b328024ce4ce109aa9cdfa6a6eb72857675915019804 -->
<!-- inspected file_document 24 dark 74d6978b10f5ae4f9cc27dd9e058ad040768cb878887cb3354ba83cd3f6733da -->
<!-- inspected file_email 20 light c3a61f07522e0cb6ede202aa911cb1580c1ce058eb2bef4dd2825457272bad57 -->
<!-- inspected file_email 20 dark 98139979cb78cf5427f296139c00be6ea5e179f2bb6254a28505781ff5a662ad -->
<!-- inspected file_email 24 light 3bc2cc3beb4266fb4287e63a6b6237cac139077037d5de08919e5279ef50e250 -->
<!-- inspected file_email 24 dark 0f739b186466a55e41114d231b3b1408f6b027c6cc1d9404c6d39d95b8540f6d -->
<!-- inspected file_explorer 20 light b8b6a01ae390bc6639e32c7aee84e8e165ff921df63322c11d350a3941cc0123 -->
<!-- inspected file_explorer 20 dark 7aeee8590b1f90bc0a267a2cc10fc0f95a89dd4e50b5e85b49f3c1b4c17c2adf -->
<!-- inspected file_explorer 24 light e074d37fce7166c2ec71d7c7400e482f599c89db50db5a1e375ca314007a3c57 -->
<!-- inspected file_explorer 24 dark 50a4f81aba1937697182b0922e590288faf256ad21ac9beec94042059f26112c -->
<!-- inspected file_font 20 light a6a5cbd2083608b863fa2042f1eade317bbd9922dbd0afbc7adb5f193f3b6cd5 -->
<!-- inspected file_font 20 dark 77e96f0065c57e65094170a537b7806a6fab2854621815f82d5ca445b16bc314 -->
<!-- inspected file_font 24 light 0ce7b5a3c19d6faca0621ba27de13b7289e15860b16940bd4440e5c2c199115e -->
<!-- inspected file_font 24 dark 215a7f5b00951a85f12a288667703ca83cca8cc7fb9167908a8ba4b9d828d706 -->
<!-- inspected file_image 20 light 4cfecbdc5b0f24aef5383bbd40ca0f2dd33bf53504a8d61e84a982b3b1d6de0f -->
<!-- inspected file_image 20 dark 462d3a1d06963b301caad7837ec160e84e614ccaee62f2f7fd52d96d030015b6 -->
<!-- inspected file_image 24 light a53dec4341f3de0fa10f63830c9f70ccc22337ea52e57108491b4fea42c4ba32 -->
<!-- inspected file_image 24 dark 2f6062e14c97c6831b7c9408f062be96f578b287c78f2f5f1a1b1df7e5660890 -->
<!-- inspected file_package 20 light eb761123a7b2ad80cb29810b3eefe39c5720ddf31770ac1111b789f53d6c17be -->
<!-- inspected file_package 20 dark 372c234202690cc275fc00ef92a0aa4485265d2a37a97ed01f7704d9b3b97d5d -->
<!-- inspected file_package 24 light fe4fa392e54bbf8d4ffc9b411d6b159d12c57c13ccd3f6fa6ac0822159601722 -->
<!-- inspected file_package 24 dark e1b443798f93462aad670317f394bfc0d73f785a33fb7ed863c0df6798fd244b -->
<!-- inspected file_pdf 20 light 25e3ba3974dcb689dac86c892ba737de4557d2bf9c203e44481b7ef081a42c9d -->
<!-- inspected file_pdf 20 dark ed83e533fc4847d6d5b82deb7b57601ff4f1d79853ee88b01d35a5dc2ccfb09a -->
<!-- inspected file_pdf 24 light 1f00dbee40b84d0b6c3e3f686ea1324ce6556cd3f9d3555724ff80e6a2e4deb5 -->
<!-- inspected file_pdf 24 dark 67502d4a8738a1ad95c2071d57a0339e38e89ac13d16ab49929c0b6190a23b21 -->
<!-- inspected file_recovery 20 light 9ee96c5d67b610380a786adbb81ff03b4d0e09391944b794d564e6031b21ff32 -->
<!-- inspected file_recovery 20 dark e0801b3336b83137091bbaaf4ea9c3cf54e021882bbee85f32803d34087bc714 -->
<!-- inspected file_recovery 24 light 8c8fab0a9b246a7866a9665a383ae1c1dbc624939e17e5803fe63566f6272132 -->
<!-- inspected file_recovery 24 dark de59e98e7be7f413ba3e40bf389d34dcc96084025f2e025f37583769176fd79b -->
<!-- inspected file_video 20 light c485bc77f58eecee42cf25997c5ef5fd84f6a67eaca34b8b290e001a64a4ade0 -->
<!-- inspected file_video 20 dark 7c49cf18670f55d1de3f0b8c75a21f1baa87cd6284465c7d04952ac190bab6a9 -->
<!-- inspected file_video 24 light 65959179d1902ab518c59476ba6da97f3f05646a8876e23ec5965c7e42829504 -->
<!-- inspected file_video 24 dark 4f3dae12c7f09d11e64270326403bccd926f2f07b364ba52a044b65b02a92d30 -->
<!-- inspected folder_closed 20 light 462d9746e43fff12941896394b6dd82e7ef3fccdd10632af1c2b20e26679a9ff -->
<!-- inspected folder_closed 20 dark 29f19bdb3f550dfcd64cf2a64417963b9cfa1a85b8a009247307dca878fdd845 -->
<!-- inspected folder_closed 24 light 154794d0e78acac05614ed3727ec4be4c46a51a7bd83a970e193fb58419a6440 -->
<!-- inspected folder_closed 24 dark eb6fc2dbe080b94f8e4ac68663840d333ce39640b81119a1d4cec0cab32f8e41 -->
<!-- inspected folder_desktop 20 light a80cb2b45ecc26685822380bcbb551f90dd38fdf102de7e3db1077e7cfba3500 -->
<!-- inspected folder_desktop 20 dark 1da7209f5483f068d96c9c9817f3660e8128b4200225c26ac91b58978925a08e -->
<!-- inspected folder_desktop 24 light 2bcd777ab8466c728584892735d76348727a0d2ed9af02d3df525f7ac19410c6 -->
<!-- inspected folder_desktop 24 dark feae1264840d24ddcbc1125aa691b56f207440ef6de423e97d82259432bd0ea0 -->
<!-- inspected folder_documents 20 light 94b31259e7585cc061b7d2ae7878bbf05314c18248b7793842895b1a18fa20c2 -->
<!-- inspected folder_documents 20 dark dcc134a2f492792ff04a3ed258ace02c6cd756a8bc6cf1097bd93160afb20624 -->
<!-- inspected folder_documents 24 light 686f316680f1087cb5423deab0ed5c3fd29da3794f9a3c049dbd4b0a5853a1ad -->
<!-- inspected folder_documents 24 dark fee1af9defdbb9e50215bc43135ac501d27a82d2caef6025b04f8cd4e53a6c41 -->
<!-- inspected folder_downloads 20 light 66119d7702ac616b48ad62c7d125755f07534d4ad6a2df9d23f67d08750873ae -->
<!-- inspected folder_downloads 20 dark 856cffad3a618ae1a2d34ea6795a2ce4cf44905cb57b590b43a7fa975a8e1199 -->
<!-- inspected folder_downloads 24 light d28a471b1d7d3a297516c5f993e15429b289a249c5aebce7944bcf50a722b4c6 -->
<!-- inspected folder_downloads 24 dark 2e3e3e96b959ce54087e8f824cebadf189a6039b0b91cabb1e1f31717e17aacc -->
<!-- inspected folder_libraries 20 light 4b872ef2392c235229004a230a3204fedc740e161b4841b4427493a608119adf -->
<!-- inspected folder_libraries 20 dark 349e8313aa0bc3ce143a99392fd1b1594375fba7326bf69b0af83dd9f9ea9ba8 -->
<!-- inspected folder_libraries 24 light b28e5e0312742e95969c7747847327f9219d43c149b7fe1946cd83ba20a9e1ce -->
<!-- inspected folder_libraries 24 dark c1eb6c5f63e9ca6ae64a7fe0a7f43139d8bf989d5f245cb198d3c44fe3cec7ef -->
<!-- inspected folder_music 20 light 716a3d2c08e99e8f989621c35392cab0d8a39b7f16b090b5f1a054d4fef8c755 -->
<!-- inspected folder_music 20 dark 4d9e42098de96377806990186759f2aa90c3a439cabca9464ebb1e543695f2f2 -->
<!-- inspected folder_music 24 light f09a31b4a01b594a35c6d0b7012ba7326b34090fa6cf84f86ae135fdc151158d -->
<!-- inspected folder_music 24 dark dd42ed43fd55037fe5b1deefd7852bc80a8381656bae3a25e50ddb337cef0be2 -->
<!-- inspected folder_open 20 light 86993c6ba200062e2106b09b00c56c810167acb336209613bf89ef2efbac66aa -->
<!-- inspected folder_open 20 dark 965282bbf812e8bde575b8de175088a79df8fb3c43e4b26fa2eced243605f615 -->
<!-- inspected folder_open 24 light 6a52cd73e3a73f6cf1edc9bffb99c5ed2a667e11d7e1f9f07ea5c0d138260fd3 -->
<!-- inspected folder_open 24 dark 2e9530910454f2a8adb05036d67f76a5f811c5bdfa32babed89a6ca3f2f71030 -->
<!-- inspected folder_pictures 20 light 95c156ed220f6e9c62afe3d47a48c6e6241df48f3515a9e7981275c0ecd5952f -->
<!-- inspected folder_pictures 20 dark 598d8b345dd56b5a23f3595531b9b4a36f87c01f849abf3b9d790a2a8e0b3a3d -->
<!-- inspected folder_pictures 24 light 797eaa841d4cad454f2d2407c3f2fbfdc519ba550fe18e95f8c35dcadb6e8065 -->
<!-- inspected folder_pictures 24 dark 07fb25105ddd7cf43f5b3bb492719c8a81939ddcc40ef80e0e14f042a2fa695d -->
<!-- inspected folder_screenshots 20 light 387385ffab1231e313ec70f8c0eb0881682e5e143d953596e276d1159899f83d -->
<!-- inspected folder_screenshots 20 dark efd0e6f8752449b038d31cdb508a489268878b84c9d970dc1c7ea899dbc9380a -->
<!-- inspected folder_screenshots 24 light 25473009e43a7a6a024522681f361bc970751a9bbfcf99ca0d9aa204fdba9b40 -->
<!-- inspected folder_screenshots 24 dark 58ec42a405cface9e370ff393a56a0bc6fcd66d5106af2d40c3b72941dfb852b -->
<!-- inspected folder_videos 20 light 592bca03ea96f892f127a1a653f59311b47449c35b786c028f5e2c30e4a5e65a -->
<!-- inspected folder_videos 20 dark aad897948f9811e85c1d7a0647c05f327322f21d59870ae232b88bbb7ca8bcb0 -->
<!-- inspected folder_videos 24 light 026e1e967869cc2d86e2424180e7a46ad3e25e69cf09a329d70f63ad24b21fb3 -->
<!-- inspected folder_videos 24 dark 347735bdbc7cc2e28664162b67b95c706bf486ccabf63fb266c72cd4ba05a933 -->
<!-- inspected gallery 20 light 3258f81befdd26d020747cd25b5f0e0d429f339253f0f3c38c3519d3261dcdc9 -->
<!-- inspected gallery 20 dark c40e0218b13ea1201de93c286691847fe02ced1ba48fb95613f09c10a7755eef -->
<!-- inspected gallery 24 light 442525098a30ae8adffa2c3c6ee365431ad91d52c1c4f8615b969116495fd620 -->
<!-- inspected gallery 24 dark abcd2b18a44f664761af78bab9364a099a3dbb2db644db33cd6fe809b6abff4a -->
<!-- inspected home 20 light c715ef539de1087ffe573174817eab3f2994c88b90de0d8edf1cbf3251d0a66a -->
<!-- inspected home 20 dark 9f58a033ee777cba4e590071f4d067b8f651c64c2e3d94fd197c99067437ba32 -->
<!-- inspected home 24 light e3e1acdfac9e268b70bb90abc42ff42a18334970a310c0a7157b4bbdf5118931 -->
<!-- inspected home 24 dark dff1f407e6b5ace2688e113104b685e9499c25f80e60181a458429301aa91cc7 -->
<!-- inspected installer 20 light a0a629303440a4cfc8968863df57958f6a3ffdf52f436e8fb942f85ec56c62ee -->
<!-- inspected installer 20 dark 3330c553c7f77e394f262055fb51985b25c5d048b114dc84b0adabe70e25a1ef -->
<!-- inspected installer 24 light f73804b3693cf6b4856e2dc9cb2f45f3c8f23f0d0e795f520ebfc320670b7cea -->
<!-- inspected installer 24 dark dd0efc11eedc5b13da15c2f3fe2854985edc2ed0db44c4f5dc861f9e96760f0a -->
<!-- inspected live_captions 20 light 2291877e67a9c27aafd8a80c6e95f721a8e751951d06471386c28c9840d149c1 -->
<!-- inspected live_captions 20 dark b518d5bc07ebc8cc2406aa440b4c6595523556745a16652de523f67e2d0741a3 -->
<!-- inspected live_captions 24 light cec342d6d3d34af664da709fd3d5146deb90359402e1bbc2829f475ca13750ca -->
<!-- inspected live_captions 24 dark f31a9251931758f5e49746f4c8765ee19b3ae70b168e9a17880928ad5ed54af1 -->
<!-- inspected narrator 20 light 3756be82299d92a5ee32e54a712b1b6a4c583360f13bf51e0cde81e6eaa6639a -->
<!-- inspected narrator 20 dark 50c0dadabf7a078c2d512aeda99f864c8c9df3f93db5a490245d263ce8d73435 -->
<!-- inspected narrator 24 light 84a448f8c4641536957366c548381177285a36a2b707152572c758ac6af878c6 -->
<!-- inspected narrator 24 dark 7401c845d04f43bfa33ef87da6937d673bc910d298a919fbfde0050eccc8433e -->
<!-- inspected network 20 light 914a7f46147b9f5945ad186de63eb4d49656b4be975c271010b2ba5a47c9401e -->
<!-- inspected network 20 dark 02c0d4be9fca5a214447421db9ba66a73c7f86ea999ba610db10647397a3b453 -->
<!-- inspected network 24 light 6e0bb08f876d187397155cd44e9981eb8dca87398dd70ddec12b18c04faba347 -->
<!-- inspected network 24 dark 36713e6bddad09635cea7128dcc847eb393c813e1d34b9aa3bc9812910220a95 -->
<!-- inspected network_computer 20 light 2cefb1cf69f708ec9c95b1803d99d187b00f4bb8e99d04d09bac8a1cb3d987dd -->
<!-- inspected network_computer 20 dark 9355fb868312e8249272fa32cf9c6f21e9aaea624b1a035d007d24ec1cbf17d3 -->
<!-- inspected network_computer 24 light bd5ea037bff9259ec82f3795319185d641607db433b2fd17474ecf0f771beeb3 -->
<!-- inspected network_computer 24 dark a4af513be2988fc1b1993f15f4c5d1a85db0f7196add92d54784a09d8ca13003 -->
<!-- inspected network_share 20 light 562b8c1c9d219f363f84b6f2456a2d9c2b9a3918d336d1e5c8eed4fdd40cfc19 -->
<!-- inspected network_share 20 dark 804360484b4bcec510253f1803fe70efeeab7c8de70250927be926cc41bd7708 -->
<!-- inspected network_share 24 light 8aca290d1da3b79542323c3ee2eadce27c88334989db726f1fe9c7a6a916edff -->
<!-- inspected network_share 24 dark 100304af7815472f1479177de30e7ecd929e80767aa53200784a27ffe335f04a -->
<!-- inspected obbrowse 20 light 1ca870e5ad954c6fb0819878ac69702a8e7448a340e1411cf8be753cc13732a0 -->
<!-- inspected obbrowse 20 dark d25fec51d4f59e7a0319b2c64106a82e1887e07dfbd589f559c4e9014b4dbc12 -->
<!-- inspected obbrowse 24 light 10db4806e5aa9e4f8442f2497d1304edb75013f839de8a2d295f9c8269ccf99b -->
<!-- inspected obbrowse 24 dark 08fe321ce6d333704782fd745a7494e61a266816bbe32f2a888e871d43ea281b -->
<!-- inspected optimize_drives 20 light 1f833177dbc555b81ca36048c3121755723dacfdd7a4675d2c07b3463474bb1e -->
<!-- inspected optimize_drives 20 dark 6258e4113140c4384f55d88019e903b8ff882e2fc6d1f107ace4bfa2745abb10 -->
<!-- inspected optimize_drives 24 light 2f6ec9a1eabfbf428af2c1e3c22fd83c9e06bc1a5fa09bc0de5ca0c55c0d53d2 -->
<!-- inspected optimize_drives 24 dark 632240a8d01261a57ae09246ad7f28ebc43c856ce3993820330b3ead88f82006 -->
<!-- inspected recycle_bin_empty 20 light 7defd15c3708728c26234c0144407fdda190a4e24ea03ed64b0922aac74f8f2f -->
<!-- inspected recycle_bin_empty 20 dark a818f5bbfafbf8a3eafc9218df877eb33b0b0cd20019b91ae904b372824c2194 -->
<!-- inspected recycle_bin_empty 24 light bbfefdc7f76456b56a2e69d5b0e62de9061cbea29430cb3efd73cb9f10bb0850 -->
<!-- inspected recycle_bin_empty 24 dark a50a6b854a6f017fc3bc918c377a2fac609b1d8959d181cfe2ab0944c89f5fdd -->
<!-- inspected recycle_bin_full 20 light f13b5b6518e597e57da66f59afb67c6bd6c4e85d700f5fcfd2e68116ac201b35 -->
<!-- inspected recycle_bin_full 20 dark 73d3d1238b272ff79c87878a43c1afefebd851aba2ee69b2f69f77d4d498058b -->
<!-- inspected recycle_bin_full 24 light b51cb93260f2c94a216f3f608fe722190f8810fff0f79e9bb63805f056dcfd06 -->
<!-- inspected recycle_bin_full 24 dark c03514d1781641344553a059ddcf9ef25b6e9eee33db80ef122fe9b1df3b42c1 -->
<!-- inspected registry_editor 20 light 8e56098b69bd2ff7740d98ccddb0f82db93507f4996389d2683874e61a6843ef -->
<!-- inspected registry_editor 20 dark 591afcf079abcd1cf86b26f9e79261d81ca2eaba6fadde48b77f8c0633a3d41f -->
<!-- inspected registry_editor 24 light 9d2f7c8d490cb47f08a9f330d63bd028d55e8cf1d58c5b6e4aeaffed596c0471 -->
<!-- inspected registry_editor 24 dark 5464a3287f243af74f0f7c5bcd937d269331229e9033e369f81cb5fe005eda97 -->
<!-- inspected resource_monitor 20 light cb8dc56f7f0effca90f8f70b3ac9fc3b5c08c1e8fc226c737c3b2a72e586eaaf -->
<!-- inspected resource_monitor 20 dark 41360109f5bf6c5066ee72e5a718bb58ac1b32e2e0070e1b00df46eb436f3095 -->
<!-- inspected resource_monitor 24 light 9ec688b0d1a93407e6a61c4959c24a0abe7064d16e8da049b3c3a897f6a0eca6 -->
<!-- inspected resource_monitor 24 dark 55f457bbdb5791def4514033f2e98980f8435cd8b0dedf14c413242033fc021e -->
<!-- inspected security 20 light 7ffc64df7614c01d7de379c6248fc2c1e797daad2aabac24a5ead46a14d4a90b -->
<!-- inspected security 20 dark 15c20af3f303abaefe00c8819bfd2366167a984f097bb291bd02823118a57dea -->
<!-- inspected security 24 light 4d47269118449fa3c099325310a9a5b54631c2ba5d288322f7fb9d69b4c22aa6 -->
<!-- inspected security 24 dark 821ee056017383b6f20a30f61f51d6a3cc8a670b9a5dc59311352934251c87da -->
<!-- inspected services 20 light c12c6d46621a109e1ee4b02b4401b1ba425a6b3306c684c553f7618ffb770a83 -->
<!-- inspected services 20 dark ea508de6ebaf15a8a0e773c3f18697b4110d6a6f0f6c4f6a441938483feffae6 -->
<!-- inspected services 24 light 7f2db965fba225dfa7b321090cc24722b1614fedffe5860dc7853a9f2c47f06d -->
<!-- inspected services 24 dark 7c995e87e68ba10681c11141bea8b25450e40c3a1df8cd78868f2fbdb3d1f336 -->
<!-- inspected settings 20 light 5d697f553f10a276d8c4e7247068f4284ac2ea5f7f810003c817eed1999a2c20 -->
<!-- inspected settings 20 dark 57a021a56a71a627d102d1bf5725cb536423c489d392d39a6acb6b843159992f -->
<!-- inspected settings 24 light ab7183f30464ee2251e2995db5698bc0c67b8e701b3c0139781d51b9b0c6149e -->
<!-- inspected settings 24 dark f57b82e5c4c9610c3cf43177fae0e89f42cf397627b303b8a7f6f3190a11e53b -->
<!-- inspected settings_accessibility 20 light bda21afec04594225c16b411f8a3eba4e154dd7b26db5331128a3535e66d7a22 -->
<!-- inspected settings_accessibility 20 dark 35fe96935272c3673c1e115bee13a6faef18971932a2b3675e636960b8359d25 -->
<!-- inspected settings_accessibility 24 light c1b959526d08540ddeb01eb1e57676f7229fb4138903e6030414d7ff410eae9e -->
<!-- inspected settings_accessibility 24 dark b2282745ee7c5a05769fb463adb2cbe3b83017011f506e8a42c3c224fdd2e598 -->
<!-- inspected settings_accounts 20 light 817863b9c124cb75e928add0c6705b32ff2a489387338b3bfbf804f48c87099e -->
<!-- inspected settings_accounts 20 dark 6616f7e1991b9f3828b2c0dbce6d46dbe94154f0a759d94a366346f335fd870b -->
<!-- inspected settings_accounts 24 light c8cf836041ea9eb3e0e126dcb841407113c729eb45d987120b4fb630775fc2ce -->
<!-- inspected settings_accounts 24 dark b1b9609206e99fca847ea8b25eb61dfe4db564d14c5742709e6bad887b46e98b -->
<!-- inspected settings_apps 20 light 7a24f1243d655263d2a2d34d32ff4d3cdc45693b18a6fe6b1e0cb187af38e8c9 -->
<!-- inspected settings_apps 20 dark f25da9f1001b341b7dd3352c7bac6df260d653b60d204306f93dcd9ae623a66a -->
<!-- inspected settings_apps 24 light 26d204d865dc9c0dbccccc4304e39b501ec0c96fd1634b09659672f313c9d67a -->
<!-- inspected settings_apps 24 dark 36834e0f4c777c5a603b22b4a8889f2a33d893a1849549532c403f91879c7689 -->
<!-- inspected settings_devices 20 light e1421a18b0c42d2439c6f76aa5dc6722bd97552fb5a9bb44645ab507403d873c -->
<!-- inspected settings_devices 20 dark 62f735b0c5b4dc4c04f80db39f1c259405aa80fa7a7780b6159e924de7f05f57 -->
<!-- inspected settings_devices 24 light 2fed65ead337fb7bab2d25efa806cd87f1c9fbe3f72816242f3b81eabb4305d7 -->
<!-- inspected settings_devices 24 dark 127d8cd4a1e614d1bb9fa2e7fe43f47ae340a48e15a208998f8fd12d13828eaa -->
<!-- inspected settings_gaming 20 light 066d19bf0b08fe0d5155aa077c9d63b5560289e4bccbdd4c682d986e07a27027 -->
<!-- inspected settings_gaming 20 dark ff5cf58058fc0fe67709334eb4c45d7cc41ae8a994175286bd60399a8d18cc49 -->
<!-- inspected settings_gaming 24 light 9b939966b45a71dd61a1883a32b7a3f3793e730e513d5a79d6af945d0fd88748 -->
<!-- inspected settings_gaming 24 dark 4e1af2eb427df007ad2684aa81304eac135ce2487901afe2d30f15fc3494f774 -->
<!-- inspected settings_network 20 light 1f311ea0c6a3e2234067a92d54109291fe417d4466c718b9015d8e13fd823899 -->
<!-- inspected settings_network 20 dark 0cf69c7910f51979713ede3f637ee858edb9e3533f78d0c70a43d72f815c1900 -->
<!-- inspected settings_network 24 light aa1d52e6a1b2c24be70a4bc62629df5855a724cd8e77b8ec6826ae076323bd5b -->
<!-- inspected settings_network 24 dark 876c9ddcb0859c6a960a785417a34d738571d8db32081883f2f6db90a0d369d1 -->
<!-- inspected settings_personalization 20 light 0c092852da72864faad4e3be971339f1ba6a3d793c58aae718bad56fce8ba47e -->
<!-- inspected settings_personalization 20 dark 9b4faf4966144edc1d5fc2383069bb24aaa7b214a2b9b5cafdba606a3648ba12 -->
<!-- inspected settings_personalization 24 light 347f7befa08f115d4c5aaf3c09a1ed34829baf7c427f85b4810f688a98e3fd7c -->
<!-- inspected settings_personalization 24 dark 8763b1d986cd8375ef761a35a167e053fdb530511744a1c41d243188db3c813f -->
<!-- inspected settings_privacy_security 20 light 1e29bbd7a2984d524413239348d4277c854f0a936921fb17ca4f4a62c151e0a1 -->
<!-- inspected settings_privacy_security 20 dark 63acb008a8aedda7b08e086980e4b11de485bb3d1256dc47665f2244cec934de -->
<!-- inspected settings_privacy_security 24 light 6511933e20981974bef9053c89950428121583056ccc9d1574b44e4cfb0c4113 -->
<!-- inspected settings_privacy_security 24 dark a81809b2b68d6af8ae1a07517bb9412462116af87ec920a6e1dd68eefe2da121 -->
<!-- inspected settings_system 20 light 86b6101bde9a31f30f3366b39bcc334c3fc1eb120578ce0829f325c23bdcd2e3 -->
<!-- inspected settings_system 20 dark 3dbc183bc963592f7b6789f9f4b985d30d1a02aabc60f3bcc493b8cc7f7f61ba -->
<!-- inspected settings_system 24 light ef0a739e4df97a3e3204f724afed50796b7a5ffeb2a65e64afa1cdce8a67e525 -->
<!-- inspected settings_system 24 dark e675b359a46aa3735586e82b496b7d305cbc0636fe8e4de47da70bc7a57f78ca -->
<!-- inspected settings_time_language 20 light 8252ea8a0c3e4caaee549fe3b7bc388024f3ef6a5d81fb04065f1250cc89218a -->
<!-- inspected settings_time_language 20 dark f63cc1ce1b113d76620006b94c00315146affb6ff78d9b30551609b162ce07eb -->
<!-- inspected settings_time_language 24 light 66c033faac66baab885c8e08cd87c3527f25d42c08ef8fb7fbddac7689a4109d -->
<!-- inspected settings_time_language 24 dark 4aeb7df593d10705a07514c749d2dbbbd8fd42497e8743bd297d12ca400150ca -->
<!-- inspected settings_update 20 light af3aa1387ff422848ffefcf2b6af483d9498238114009cd3f6d32573f46fd9a7 -->
<!-- inspected settings_update 20 dark 6f2c3c8202ef9c90a5916c66aba92e88f7a354ab56cc177510d63973a65c15a0 -->
<!-- inspected settings_update 24 light 8c09c5c1de0c3c3dd18a2655ac2f71f06c6cbe3a38d0d1705af193802307ded6 -->
<!-- inspected settings_update 24 dark 7c6794f0cc8264dd61aa759d24e256352058f21b607d25353949cf6e2b08c8a9 -->
<!-- inspected snapshot_manager 20 light 8b747d18762d9e76d9433c17522b2715e764743a8f63bfdd8a6250f1fa5e7c1b -->
<!-- inspected snapshot_manager 20 dark d797b99663909fbc858326ad51211a3348dcb5c7a0f6022ed7fd7b3521af0d00 -->
<!-- inspected snapshot_manager 24 light 8df5f0e23937ef3fbd1ac404fdf861657471663f7ddd7a639969e666739c3511 -->
<!-- inspected snapshot_manager 24 dark 113b749792b13e9f5865efaae3ad223b9c2d13b84e6940e6401f6f5d8057e830 -->
<!-- inspected start 20 light 8e03760d359e3d244e9cf57d68d140ace1fef280f9828c493139348ca21ca901 -->
<!-- inspected start 20 dark 49f24b93355df6b075861de4a6c3dc099c7c9af4162c6024227f9ac9eec6bdbc -->
<!-- inspected start 24 light 5f24b533988a7bd2b7d47195834738580fac8011b1614ef1201400f303e562c8 -->
<!-- inspected start 24 dark 753015270b26d670bb9ad126088e21d75c4b976638cce68d3e243e046a05828b -->
<!-- inspected store 20 light 3c80a055c78de6aae32dac05b2179369126b2a18a8b9fa7e0a213f00adbb546c -->
<!-- inspected store 20 dark b5fbeb66cda7f022258c0962816522212a827f127020c365d80305d2c08edf11 -->
<!-- inspected store 24 light 55927795c0009138dbb5ddccc5ef653aace272cc0aab26cda5cbfa9deaf9ea1e -->
<!-- inspected store 24 dark ae9939939d49bef071f437272038c6e728803105b291cd5f6023cdd18a25177c -->
<!-- inspected system_information 20 light 9c7ebe729f799404f8b35ca0ee1b54fbd73f752726794c689f0169bf5ada3ad0 -->
<!-- inspected system_information 20 dark e95e18fbb5b186d80cb3f996949201ef2f08114df2c6ce35c3649c66e281daaa -->
<!-- inspected system_information 24 light cfe45a2a05053ac82df0b6160865adf762dd3d275f533ef51a430f220ecb68b1 -->
<!-- inspected system_information 24 dark 8ad5ebfc5f011adbc7de24b9f14ad5d797909cb1729c5fc6274d5c999382c043 -->
<!-- inspected task_manager 20 light 4f6eddbb226bfc59b5f945ace5fc4643a99bc762aec515376be5e1a46fd328d5 -->
<!-- inspected task_manager 20 dark 3c6ac5ed1e28c2d35a714d0ead40e5867f2f2297dc01f4c00acc8a3798a5d1e3 -->
<!-- inspected task_manager 24 light a8ea1e9ed627d7a20b2c4171bb697c92e7919a4b2bf53c956b5994770f0af0ad -->
<!-- inspected task_manager 24 dark 690aa5492b1ae34180fd0fe0f9332a4054623e4d1c47f4d7d20544e57cf7eefa -->
<!-- inspected task_scheduler 20 light 493bb8a4897f544667092d5fd93170c3921669b9602233abe822599ff3201c66 -->
<!-- inspected task_scheduler 20 dark d8e0c1d56f3d5c47981a0ce6a6814d8a8ed6604e29f7cd8141d7e47e95343fd0 -->
<!-- inspected task_scheduler 24 light a9d56623bf18235a2f8c832eb3274001187a425568c2dddae048fdb2965eb06f -->
<!-- inspected task_scheduler 24 dark f079981d3ab9a39dc42ba1cdb3aae74ee083846785d6290f6726547c726a8d66 -->
<!-- inspected terminal 20 light 07688b9291b8a3e666495128a4c70cb47083dbb8cd2e56fa8adad59ddf13736b -->
<!-- inspected terminal 20 dark 1b8cae44d1a52efad86998344bca059fbc576693a8565c509e3674de1fef97ea -->
<!-- inspected terminal 24 light 9b122e7df85ef557414cb2978d1cd86fce823c78c2cc74a8372d24c495f9f7ac -->
<!-- inspected terminal 24 dark 4f2986f5839382789f865ef089b5447e1c6587251acd15f3f5fccb711fc3e3cc -->
<!-- inspected text_file 20 light 91a744ca1c3bedfef8263f19e361da0d0ef3add69aba6459551cfbcd8b131cb0 -->
<!-- inspected text_file 20 dark 3b13e339010eccb08a4aaabc8e25650e1d076c4735aa5b331becff8bc11cd8e9 -->
<!-- inspected text_file 24 light 9e9e8be2de8494f0e8a318e79a4f4b0abbc43dfc4493f2c370ce3cb15c68bcd2 -->
<!-- inspected text_file 24 dark 67f869c8d7d526d10f1b4ca2422388eccfda578d598dac59d63c8f04c71c49a4 -->
<!-- inspected user_avatar_default 20 light 12b6125d4a302e6ef480c99415767a92b6fb18ea143cf405aebab8cb7d0100a2 -->
<!-- inspected user_avatar_default 20 dark 2363341a087b1fc4651e248455bceccc878ddf22057f2e3dd3537104d624b077 -->
<!-- inspected user_avatar_default 24 light 8bc44698f4fe6c12d1174e88cfbb4a554f20068341fac9554836545130f7a9f5 -->
<!-- inspected user_avatar_default 24 dark dcd3178430520ba957d8e5714a213c50fab574c7c89cf2a94c908e3798e8675a -->
<!-- inspected user_folder 20 light ed32ae77092a7b426d216fc070cc24b1e8dfcc1a70ec01162510e71d137e2f47 -->
<!-- inspected user_folder 20 dark 85b1f3553eac984d1874dc16531453d58f830a4e1fca1fbb11d0acaba8a49f5f -->
<!-- inspected user_folder 24 light 3c331712d4d5014e0eb9219980160349dd8a1d4233521052e9091fb6b6e8491f -->
<!-- inspected user_folder 24 dark 7a035e51c27b0b3e1a8fff001427ee93e7423ce4e8add287cf598860b321e855 -->
<!-- inspected voice_access 20 light fc7934eeeb73afd35a460c952c62275a9f5502b84df842eba92897cbec9ad0e8 -->
<!-- inspected voice_access 20 dark aa94853e8f303cbae8d48f39b9dcb35ebaf549fad43f2a3e6f2c60f63fb9b4da -->
<!-- inspected voice_access 24 light fc5461d56238621550de8deddcc74ff51011c94f348b57f39356773f0de64f17 -->
<!-- inspected voice_access 24 dark 50e8ce71d8bd730b9632cedd8329e65f69079d1ed12e3aaaebb40e00b0c1e040 -->
<!-- inspected widgets 20 light 3acb878824a1324f0b37b58597a405c62f2ac82ae8ac1dd401113f39ad8db0ed -->
<!-- inspected widgets 20 dark 66f6c3645303a742e66af3878aa199b55ab876fed785d3ca757c37bad19ea0a7 -->
<!-- inspected widgets 24 light 4d9fb3da98e013be2033d57fa0eebbf6415ff4b9440948857cc0b280e459c2ce -->
<!-- inspected widgets 24 dark 33749656f93b862c7dec9a42dfce8e2cd69e352a505c2b80ba3766fd1436b500 -->
<!-- inspected windows_tools 20 light ec6467605e73451ddfe5da3d1c4e8ffdebc02588d7a87c5e515ecf7154a412a7 -->
<!-- inspected windows_tools 20 dark a7f3ca258f78cac8c6b976f6ea59bb1dd1b830373233b37dc06d9595611abd77 -->
<!-- inspected windows_tools 24 light f7f0e6699a0f57b1feb2f7456eabe0589176a4b556a431ada089f26249c95afe -->
<!-- inspected windows_tools 24 dark 07284023cd3aeb0208f549f3f4008b6a5f38c35433305bb990650c4e6c308a60 -->
