# Changes

What changed for the people who use the program. The newest version is at the top; the version of a copy is in
Settings › General › About and in `optiscan --version`.

## OptiScan 135i 1.3.4

- **Mirror, for each picture**: a button in Edit and in Cut. Left and right change places; click it again to put the picture back. Dust
  marks, straightening and cropping go with the picture, and the files come out as shown. A raw DNG stays as scanned.
- **The light parts of a slide are no longer cut off at another film's white.** After an Eject the app took the next holder for the
  same strip unless New strip was pressed, and developed its slides with the white of the film before. An owner's white house
  lost a tenth of its pixels to plain white by the numbers of four slides of a harbour at dusk, at any exposure. A scan made so
  comes right when it is opened again in this version; it need not be scanned again.
- **Other film in the holder starts a new strip by itself**: the new preview is compared with the one before.
- **OptiScan works for a slide again when its long pass has more than twice the light.** The app expected that pass to read
  brighter by as much; a 135i's passes are levelled, so it does not, and the pass was left out as one that "does not follow the first".
  Worked out on a real slide's data; not tried on a new scan yet.
- The user guide shows four mounted slides on a real 135i, and says what Scan twice gave when measured there.

## OptiScan 135i 1.3.3

- **A mounted slide with a dark band across it is one slide.** The band was taken for the holder between two slides: an
  owner's upright picture of a harbour at dusk was counted as frames 4 and 5, and its dark end was left out. Cut › Find again
  puts an earlier preview right.
- **The holder is known by its tab, whatever Frames is set to.** With Slides still chosen from mounted slides, a strip of six was
  taken for a slide holder with seven frames. The app now goes by the holes in the tab and says so; the other way round too.
- **A dark band across a picture in the strip holder** does not part it either: its window is taken whole, in a preview and in a
  whole strip at high resolution (an owner's at 4000 dpi was cut in pieces). Older scans are looked at anew when they are opened, unless
  they were edited or cut by hand: then Cut › Find again.
- The user guide says what OptiScan gave on a dark slide scanned on a real 135i: some 40 % less noise in its darkest tenth.

## OptiScan 135i 1.3.2

- **Scan twice of a slide repeats its main pass**, the one that serves the whole picture. With OptiScan on it repeated the long
  pass, which is good in the shadows alone: a real slide scanned so on a 135i came out as noisy as without. Worked out on that slide, the
  noise is a third lower now, and the scan is shorter.
- **A pass that gave the picture nothing is said** at the end of the scan, with the reason, and noted beside the scanner's logs.
- **The app warns when the film looks like another than the one chosen**, such as slide film with Film on Colour, with a button to change it.
- **The frames of slide film are looked for as slides when the scan is planned** too, so that a dark end is not left out.
- **OptiSave keeps more detail**: half as many pixels again as the detail measured in the frame, before 15 % more.
- **The look for updates is for this version**, on its own GitHub page. The official program's versions are no longer announced.
- **Help › OptiScan 135i User Guide** opens the A5 guide, which is inside the app. So does User guide under Settings, General.

## OptiScan 135i 1.3.1

- **Connect names another copy of OptiScan that is open**, NordicLab's own or an older one, and asks you to quit it. Two copies
  would want the same scanner and write the same settings, and the second one only said "USB error". VueScan, SilverFast and QuickScan Plus were
  named before.
- The user guide has a section about calibrating, the missing options, and what was tested on a real OpticFilm 135i.

## OptiScan 135i 1.3.0

All from NordicLab's OptiScan 135 0.4.0, fitted into this version.

- **Dust: Remove object** takes a large thing out of the picture, a wire or a stain: paint over it or draw a line round it, then Remove.
  The place is filled from what lies round it, with the grain of the film.
- **Dust: Repair this piece** (P) repairs only the piece on the screen; the marks elsewhere wait. The arrow keys go from piece to piece, up and down too.
- **Dust: Erase is called Erase mark**, and says that it rubs out marks, not the picture. The Area brush is gone: a piece looked through in Mark counts as checked.
- **A finished DNG.** Export › DNG › Finished holds the picture as you see it, dust repaired, for Lightroom and Camera Raw. Raw scan is as before.
- **Closing the window never deletes a scan** and asks nothing when nothing is at work. Delete project… in Export is the only way to delete one.

The folders of a scan stay as they were, so earlier versions find the dust marks. Marks of a scan opened in OptiScan 135 0.4.0 are found too.

## OptiScan 135i 1.2.2

- **Black and white TIFFs are a third of the size.** They had the same picture three times, as red, green and blue; now they are grey, 16 bit
  as before. Export › Grey, on for black and white film; untick it for a program that wants RGB.
- **Mark dust is not ticked for black and white film.** No infrared pass was made for it, but the ticks said so. They come back with colour film.
- **Export shows a frame as it is cut now**, after it was trimmed or its sides were moved (after NordicLab's OptiScan 135 0.4.0).

## OptiScan 135i 1.2.1

- **Edits are always saved.** Choosing 25 %, 50 % or 100 % during the plain look (Space) gave that frame a zoom that is no number, and
  every later change of the frame was refused. The zoom now leaves the plain look first, and a bad zoom never stops a save.
- **OptiScan on slides needs far less memory** (about 2 GB at its highest where it was 3.5 GB). The picture is the same.
- Requests that come from another website are refused even when they do not name it.
- Invisible characters are taken out of file names.

## OptiScan 135i 1.2.0

- **Highlights and Shadows in Edit**, from the official program (NordicLab, after 0.3.6). Highlights below 0 brings back a sky or mist that is nearly
  white; Shadows above 0 opens what lies in the dark. The rest of the picture and the colours stay. They are in the exported files too,
  can be kept in a look, and work for colour, black and white and slides.

## OptiScan 135i 1.1.5

Three repairs from the official program (NordicLab, after 0.3.6), fitted to this version. Tried on made-up passes, not on a scanner yet.

- **Scan twice and OptiScan keep the sharpness of one pass.** The passes of a frame are put on each other to a fraction of a line and of a pixel, with
  their tilt, over the whole width. Before, they were moved by whole pixels across and the tilt was not seen: fine detail was lost, and in shadows
  the joined frame could be worse than a single pass. For slides too. For scans made from now on. Found and written by sipkewoudstra.
- **A good pass is no longer dropped** when its first lines came without light. Measured by sipkewoudstra.
- **An export of more than a minute said "Export failed: Load failed"** while every file was written. The window now waits for the end, and
  says what really went wrong when something did. Found by sipkewoudstra.
- One damaged number in the saved corrections no longer keeps a scan from opening.

## OptiScan 135i 1.1.4

- **Negatives keep their skies and their shadows.** A pale sky is the densest part of a negative, and rows of it were taken for the plastic of the
  holder and left out when the picture was measured: the sky came out plain white. A picture could also only be made lighter, never darker, and got
  a strong contrast on top, which turned hollows to plain black. Each picture is now set by its own dark, middle and light places. Tried on an
  owner's strip and on negatives made from landscapes whose originals were there to compare with.
- **Colour negatives start with a contrast of 1.30** in place of 1.80. The slider in Edit still goes up to 3.
- Earlier scans of negatives are measured anew when they are opened, and look different. Corrections made in Edit stay and are applied on top:
  Reset frame takes them off. Slides are as before. The scans themselves are not touched.

## OptiScan 135i 1.1.3

- **A pattern of your own for the file names takes any words.** A word of your own in brackets, such as {kodak}, is taken as plain text. Before, the
  export stopped with "is not known". Buttons put in the words the program fills in: Name, Film, Camera, Date and Number.

## OptiScan 135i 1.1.2

- **File names in Export asks for its words where you choose it.** Every choice other than Usual names opens the fields it needs (Name, Film,
  Date, or a pattern of your own) right below, with an example of the name as you type. Before, they could only be filled in under Photo
  details, further up. The fields are the same ones: what is written in one place is in the other.

## OptiScan 135i 1.1.1

- **Report a Problem and the GitHub links open the page of this version**, not NordicLab's, who did not make its changes. New official
  versions are still looked for at NordicLab's.

## OptiScan 135i 1.1.0

- **OptiScan works for slides.** With Film on Positive the tick makes one longer pass (four times the exposure, as far as the scanner goes) that
  is used for the dark parts of the slide only. In measurements on made-up slides the noise in the shadows fell to about a third; Scan twice
  brings it to 0.71. Where the bright parts spill over in the longer pass, it is left out and the first pass stays as it was.
  Not tried on a scanner yet.
- **Scan twice and OptiScan lie better on each other.** The last lines of a picture, and pictures with a straight horizon along the film,
  could be joined some lines off.

## OptiScan 135i 1.0.2

- **The boxes set in Cut on a preview go for the scan.** A frame made smaller, larger or moved there is cut so in the scan; one taken out is not
  scanned, one put in or split has a row of its own. Each picture is still scanned whole, so its box can be made larger again without a new
  scan. Before, the scan went by the frames the preview had found.

- **Edit no longer stays empty after a long scan.** When the Mac took the graphics away from the window (the screen slept, another graphics
  chip), the picture was gone till the program was started again. The window now takes them anew and loads the picture.

## OptiScan 135i 1.0.1

- **Mark dust and Scan twice are for single images only.** Their two boxes under "Whole strip, high resolution" are gone: that scan is one plain
  pass. Both are in the table of the frames, a box for each image, once a Preview has found them.

## OptiScan 135i 1.0.0

OptiScan 135i is a modified version of NordicLab's OptiScan 135 0.3.6, with a name and versions of its own. Its settings and scans are those of
OptiScan 135, where they were.

- **Mark dust and Scan twice, image by image.** The table of the frames has a box for each: Mark dust (on at first) takes the infrared picture of
  that frame, from which Dust marks it; Scan twice makes its longest pass once more and joins the two, for cleaner shadows. A click on the head of
  a column sets it for all frames.
- **OpticFilm 135i: above 3600 dpi.** Scan has "Whole strip, high resolution": the whole holder at 7200 dpi with both rows of the sensor, the
  highest the scanner has, for files at any resolution from 3600 to 7200. Straight after Connect, before a Preview; about ten minutes, 9 GB of room
  while it is made. The commands are those of the vendor's scan as recorded; from the application it ran on an owner's 135i on 2026-12-29, at 4500.
- **Dust from the infrared for that scan.** A box, off at first: after the scan a pass by the infrared light alone, on the way back from the far
  end as for the frames, laid on the scan by the dust both show. Dust then marks the frames by itself. Two to three minutes more. Its commands
  ran on a 135i after scans at 3600; after one at 7200 not yet.
- **The strip scanned twice.** A box, off at first: the scan at 7200 once more, and the two made into one, laid on each other by the grain of the
  film. A third less noise, as from twice the exposure, with no setting of the scanner that has not run. Not tried on a scanner yet.
- **Mounted slides are found whole.** Of slides with a dark foreground only the bright part, the sky, was taken for the width of the film: every frame
  was cut to it, and the first slide was scanned from 40 mm on, a third of the way into the picture. A mounted slide is also no longer divided in
  two at a bright place. A slide too dark to be seen in the preview, or seen in part, is put at its place in the holder and scanned with the others;
  it was left out before. An empty place stays out. Found on an owner's 135i on 2026-12-29.
- **Slides are scanned a quarter quicker.** What lies between two mounts is passed over at 300 dpi and no longer scanned like film. Film strips are
  scanned as before.
- **The strip on top.** In Scan the strip lies along the top and the large picture under it, both with the film from left to right, so a landscape
  frame stands upright while it is scanned. The button "Strip on top" puts the strip back at the left, as it was; the choice is remembered.
  Cut has the same: the strip with its boxes along the top, the chosen frame under it. A film put in the other way round is turned so that its
  photographs stand upright; its first frame is then at the right. With Shift a box moves slowly.
- **Straighten and crop.** Export turns a frame by up to 15 degrees and cuts it to a shape (3:2, A paper, 4:3, 5:4, 7:5, 16:9, square). Done last: Edit and Dust show the whole frame.
- **Photo details.** Caption, date, film, camera, lens, place, photographer, copyright and keywords go into every TIFF and JPEG (EXIF and XMP).
- **File names of your own**, from those details and the number of the frame, and **a contact sheet** of the ticked frames, A4 or A3.
- **Looks.** Edit keeps the corrections of a frame under a name, for frames of any strip.
- **A size of your own for a TIFF or a JPEG.** Export has a Size for each format: Full size, Custom dpi, Long side in pixels, or Print
  size (A5 to A2, A3+) at the dpi of the print. The line under it says how many pixels and centimetres that gives, and when the
  frame would be enlarged. The scan itself is made as before. A print-size file is marked with the dpi of the print, so it opens at its size on paper.

## 0.3.6 (2026-12-27)

Tried on models of the scanners and on simulated scans; this version has not run on a scanner yet.

- **For those who work from the sources: the code is in folders.** The driver, the editor, the page, the tools and the tests are sorted by
  what they are for, each folder has a README that names every file in it, and docs/README.md says what to read for what. The program
  and what is sent to a scanner are the same. Commands: `python -m optiscan` and `python app/server.py` as before; the tools have moved
  (`tools/positive.py` is `tools/passes/positive.py`), joining the passes of a frame is `python -m optiscan.picture.merge`.
- **Go on working while the scanner scans.** When a scan ends while you are in Cut, Edit, Dust or Export, you stay there, on your frame. The
  top bar says which frames are scanned; click it, or go to Scan, and they are added to the film with everything you changed meanwhile.
  Before, the page went over to the new scan by itself, and a correction made while it was being opened could stay behind in the old one. Raised by alfonscarpio.
- **Room on the disk.** Scan › Scans says how much is free, and the top bar when less than 10 GB is left. Every scan of frames is a
  folder with the whole strip in it; Earlier copies… lists the folders that a newer scan of the same film holds whole and removes those you
  tick, after comparing every line. Nothing is removed by itself.
- **The frames stand upright in the column of Scan.** The strip beside the large picture shows each frame the way up it has in Edit. The large
  picture stays the film as it was read.
- **Edit without the strip on the left.** It showed the same frames as the row along the bottom; the picture has its room now.
- **The whole program from the keyboard, or from a pad of keys and knobs.** Keys for the windows, Connect, Preview, Scan, Stop, Eject, the
  exposure and OptiScan of a frame, moving and enlarging the picture, brightness, contrast, saturation and the colours. All of them are in
  Settings › Keys, sorted by what they are for, and can be changed. Which open pads fit and a layout to begin with: docs/keypad.md.
- **A journal of your actions for a report.** Off until you switch it on in Settings › General. The program then writes down which
  controls you press, what you choose, the keys and the time, in a file on your computer: it shows where the program is in your way.
  What you type, the names of scans and folders and pictures are never in it. Nothing is sent: Report a problem… offers to put the
  journal into the zip, and Delete in the settings removes it.
- **A scanned frame stays as it is when the one beside it is added** (135 and 135i). The pass of the new frame went over the last lines of its neighbour.
- **Learn from my exports, being tried.** Off until you switch it on in Settings › General. The program then notes with what corrections
  you export each frame and offers them for other frames: Edit has a button Learned under the number of the frame, which applies
  them on top of Auto, and Auto beside it, which takes them off. Only what you did alike on one strip after another counts, so
  there is nothing to apply before the second strip. No frame changes until you press the button. What is learned stays in your
  scans folder and is sent nowhere; Forget removes it. There were too few real edits to show how much it helps.
- **Dust: small specks are found in the infrared too.** The infrared picture is soft, and most specks under 30 um were too pale in it to be
  marked. They are now looked for where the colour picture has a small dark spot. On 13 frames of a 135i and an 8200i this adds 40 to 130 %
  to the marks, with one or two in a hundred of them wrong. Frames whose infrared marks are there already keep them:
  press Redo from infrared in Dust to look again. Reported by alfonscarpio.
- **A notification when a scan or a dust repair has ended.** Off until you switch it on in Settings › General: "Notify when a scan or
  repair ends". It comes for work of more than 20 seconds, also when it failed, and not for what you stopped. On a Mac it is shown
  under the name of Script Editor; Linux needs `notify-send`; Windows has none yet. Asked for by sipkewoudstra, who wrote the first version.
- **Edit, Dust and Export say when the open scan is only a preview**: "Preview only: not scanned at full size yet". Suggested by sipkewoudstra.
- **What you correct on a preview goes over to the scan.** Colours, tones and turns set on the preview were left behind; the first scan of
  each frame at a resolution now begins with them (8200i and 8300i: the first scan after the preview). On a strip, a frame scanned again keeps what was set in its scan. Dust marks do not go
  over, and a new preview begins without corrections.
- **Choose the scanner's buttons**: Settings › General › Scanner buttons says which button makes a Preview and which a Scan. New for the
  8200i and 8300i (IntelliScan and QuickScan); on the 135 and 135i the three film buttons. A film button no longer ejects, the Eject button does, and
  one action has one button.
- **Cut: a frame turned twice in a row** no longer shows in the shape of the first turn with a second copy over it. Found and first repaired by sipkewoudstra.
- **Cut says when the trim is not applied**: on a scan nobody has cut yet a note says that the remembered "Trim the edges" waits for Auto
  crop. Suggested by sipkewoudstra.
- **Export has a Stop.** An export of a strip with dust repairs takes many minutes and could not be ended. The files already written stay, the
  one in work is left out, and the pieces of a repair made so far are kept for the next time. Suggested and written by sipkewoudstra.
- **Cut: a frame removed can be put back** with "Put it back" or Ctrl/Cmd+Z, with its corrections and dust marks, until the frames are
  changed again. Suggested and first written by sipkewoudstra.
- **Copy to all frames asks first** when another frame has corrections of its own that it would write over. Suggested and written by sipkewoudstra.
- **"Not saved" is red and tried again** every two seconds; before, a correction that did not reach the program waited for the next one. The
  Dust page goes on following its repair when a request fails; before, it stayed locked with Stop on it. Found and written by sipkewoudstra.
- **Dust: a mark lets the speck under it show**, with a thin white edge, and the ring of the brush is seen on any picture. Suggested and
  written by sipkewoudstra.
- **A slow disk holds up the scanner less** (135 and 135i). The lines, and the log of a 135i, were written to the disk between two reads, and a
  write now and then takes a third of a second or more, which kept the scanner waiting. In a quick infrared pass that can leave the holder a
  frame off. They are now written beside the reading. Tried on models of the scanners only. Reported by sipkewoudstra.
- **Zooming into a frame while it is scanned** showed parts of it lighter or darker than the rest the first time: they came without the
  correction of the levels. On the screen only, the files of the scan were right.
- **TIFFs name the program and the scanner**, as the JPEGs do. Asked for by sipkewoudstra.
- **Windows**: folders inside the home folder are shown from "~" again, and when run from source a folder with an umlaut in its name
  can be chosen. Not run on Windows yet. Reported by sipkewoudstra.
- For developers: a driver for the Fujifilm Frontier SP-500 is being written in `optiscan/sp500` (docs/sp500.md). It has not met a scanner, and the
  application does not know it.
- For developers: the tests run two at a time on a computer with less than 12 GB of memory, and several no longer hold files open or assume
  a Mac's paths and encoding (first repairs for Windows, not tried there).

## 0.3.5 (2026-12-26)

- **OpticFilm 8300i, as an experiment**: the application scans with it as with an 8200i, a frame at a time, at 1200, 3600 and 7200 dpi,
  with infrared. Every step but 7200 has run on an owner's 8300i SE in the Scanner Tester; the application itself has not met one
  yet. The holder's edges are found in each frame. Thanks to the owner for the run.
- **A strip shorter than the holder came out blue**: the light of the empty windows was taken for the base of the film, and so
  was the light past the end of the film in its last window. Both are now left out, in the preview and in the scans. Open such a
  scan again and its colours are measured anew. The empty windows were reported and repaired by sipkewoudstra.

## 0.3.4 (2026-12-26)

What concerns the movements of a scanner has run on models of the scanners only, not on a scanner yet.

- **Frames of any length are found better in an open holder**, their number too, without naming a format: by the breaks between the
  pictures and the lengths they leave. A clear band across a lone panorama no longer cuts it in two, two frames with a very narrow
  gap are no longer one, blank film is no frame, and one picture as long as the holder stays whole. Where the picture leaves it
  open, Split and Merge in Cut are still there.
- **Dust: All frames** repairs every marked frame of the scan in one go. On scans with an infrared picture it first finds the dust in
  frames not opened in Dust yet. Stop keeps the frames that are done, and other frames can be looked at meanwhile. Asked for by
  alfonscarpio.
- **Dust: holes and scratches in the emulsion** that show dark on a negative (light on a slide) are repaired under their infrared
  marks too where the film around them is even; the marks were counted as repaired and nothing was done. After a repair the page
  now says how many infrared marks changed nothing. Frames with infrared marks repaired before want Repair once more, or All
  frames. Reported by sipkewoudstra.
- **Dust: a fault of the sensor is no scratch.** Dirt on the sensor or a pixel gone bad after the calibration drew a line along the
  whole infrared picture, and Dust marked it as a scratch in every frame. Such a line stands in the same pixels all along the
  frame, where a scratch of the film wanders; it is now left out. Redo from infrared does it for frames marked before.
- **135i: dust marked from the infrared of the next frame.** When the computer was busy during an infrared pass, the holder could
  end up a frame off, and the marks of one frame were laid on another without a word. The program now compares the dust: it gives
  each frame its own infrared where a neighbouring pass has it, leaves out what belongs to no frame, and names the frames to scan
  again. The slip itself can still happen; Forward only, in Settings › General, seems to avoid it. Reported by sipkewoudstra.
- **A strip changed with the scanner switched off**: Film chosen for the new strip still changed the scan of the old one when it was
  open. Reported by sipkewoudstra.
- **Windows: the end of a scan could stand still for five minutes** with Join frames during the scan switched on, when its helper
  process had died. Reported by sipkewoudstra.
- **Black and white film: no infrared pass** on the 135i and 8200i. Silver is as dark in infrared as dust, so nothing was marked
  from it, and the pass only took time. Set Film to B&W before the preview.
- **Settings and calibration left behind in Documents/OptiScan**: when the program could not read them there while it moved to
  the new scans folder (a file taken off the disk by iCloud Drive), it never tried again and said nothing. Now it tries at every
  start until they are there, and Settings › General names what is missing. A calibration lost that way comes back by itself.
  Reported by sipkewoudstra.
- **Windows of the strip holder without film** are not ticked for Scan and not counted: "4 frames, 2 empty".
- **Closing during an export** cut it off without a word. The program now asks: Close when done, Close now or Keep open; the same
  while dust is being repaired. A scan that is being exported or repaired cannot be deleted.
- **Cut: a turn or a correction made while frames were being taken out or added** could land on the neighbouring frame. The page now
  waits until the frames have their new numbers. The Delete key in an open dialog no longer removes a frame behind it.
- **Forward only near the end of the holder**: a pass that would run past the end is noticed before the scan, which then goes there
  and back and says so.
- **A scanner switched off and on** while the program ran was still taken to have its holder loaded.
- **Joined passes with open light in the frame** (the end of the film, a hole) could stop the join of the frame.
- **A dust file that cannot be read** for the moment is no longer taken for an empty one and written over.
- **Command line**: a full disk during `scan --plan` or `speedtest` lets the scanner bring the holder home, and too little room is
  said before anything moves; `oneway` brings the holder home whatever goes wrong after its preview; a missing numpy is said before
  the pass; `--infrared` on a 135 is refused; VueScan and SilverFast running are noticed as in the editor.

## 0.3.3 (2026-12-26)

The new motor steps have not run on a scanner together with the scans of this program yet, only on models of the scanners.

- **The holder could stay inside after a preview**, the motor whining, on one owner's 135i: four of five long ways home stopped short.
  This program moved the holder in finer motor steps than Plustek's; with Plustek's steps the same scanner brought it home all
  nineteen times. The quick moves of the holder are now made in Plustek's steps, on the 135 too, where they are somewhat louder and
  slower. The scans themselves are made as before. Reported by jlwilliamsomaha.
- **Motor steps**, in Settings › General: Standard (Plustek's), or Fine, the quieter ones used until now.
- **A colour scan could turn black and white** when Film was set to B&W for the next strip while it was open, or when it was opened
  later. Every scan now keeps its own film. Film in the Scan window is for the film in the scanner; Edit has a Film of its own
  for the open scan. A scan that came up as the wrong film: open it and choose the right one in Edit, its corrections are still
  there. Reported by alfonscarpio.

## 0.3.2 (2026-12-25)

This version has not run on a scanner yet. 0.3.0 has: an owner of a 135i scanned colour and black and white film with it.

- **Dust repair is quicker on very dirty frames**, where 0.3.0 had become slower than before: marks and small specks are worked on many
  at a time. A 3600 dpi frame with about 17,700 marks took 29 seconds instead of 43 on an M3. The picture is the same. Found by tsaijack.
- **Dust repair is quicker on Windows computers with a graphics chip**: the model runs there, through DirectML. A 3600 dpi frame
  with about 3,000 marks took about 40 seconds instead of 70 on a Ryzen laptop with a Radeon 890M, the only one tried. Without such a
  chip, or when it fails, the repair runs on the processor as before. By tsaijack. The Windows build holds DirectML of Microsoft for
  it, which is not open source; its terms are in the notices.
- **Use the graphics card**, in Settings › General on Windows and on Macs with an Apple chip: switched off, the dust repair runs on the
  processor, which is slower.

## 0.3.1 (2026-12-25)

This version has not run on a scanner yet, like 0.3.0.

- **Memory: a slider in Settings › General** says how much memory the program aims to stay under, from 2 GB to all the
  computer has; half of it unless you choose. Below the slider stands what the program takes now. With less it does fewer things side
  by side and is slower. One very large frame may take it over the limit for a moment: a 7200 dpi frame needs about 5 GB.
- **The program gives memory back when it rests.** It let go of a scan before too, but macOS kept 2 to 6 GB of it in the
  program's name. A 3600 dpi scan that is open and not worked on takes about 0.25 GB now, and 1.3 GB when dust was
  repaired in the last ten minutes, because the model stays ready for the next repair.
- **On a Mac a repair or an export goes on at nearly full speed when the window is covered by another one.** macOS slowed the
  program down there, a repair to a third of its speed and less.
- **Dust repair is ten to twenty times quicker on Macs with an Apple chip**: a frame with 754 marks at 3600 dpi took about 15 seconds
  instead of about four and a half minutes on an M3, one with 1259 marks at 1800 dpi 37 seconds instead of nearly six
  minutes. The model runs on the graphics chip there, and small specks go to it sixteen at a time. On other computers it still
  runs on the processor, in less time than before too. Both ideas, the rewritten model and the specks put together, are
  tsaijack's.

## 0.3.0 (2026-12-25)

From what owners of an OpticFilm 8200i and a 135i sent. This version itself has not run on a scanner yet.

- **OpticFilm 135i: the infrared lay beside the picture on dense frames**, so the marks fell beside the dust. Found by
  sipkewoudstra, with the repair.
- **OpticFilm 135i: the infrared lay about a millimetre beside the picture in a panorama holder**, which has no bars to
  place it by, and nearly every mark missed its dust. It is placed by the dust itself now, in every holder. Reported by
  alfonscarpio. A scan already made keeps its old infrared: scan the frames again.
- **OpticFilm 135i: the infrared follows the dust along the frame**, because the holder does not move quite evenly, and also where
  the first frame after a turn swings aside, as tsaijack measured on theirs. Only the infrared: the picture of such a frame is not
  straightened.
- **A long scratch along the film was marked and repaired in pieces only.** It is marked along its whole length now, and
  repaired where it is faint too, also when marked by hand.
- **An export never writes over an earlier one**: a file that is there stays, the new one is called `frame-1-v2`, `-v3` and so on.
- **Dust marks stay when a frame is cut anew**, also when two frames are made one or one is made two. What lies outside the
  new frame comes back when the frame reaches it again.
- **Scans made before can be opened again**: Scan › Scans lists what is in the scans folder, with every scan's corrections as they
  were left, so film can be scanned now and edited another day. Closing the app does not ask whether to delete such a scan.
- **A dust repair can be stopped**; the next Repair goes on from the pieces already made. All three asked for by alfonscarpio.
- Edit: hold `\` to see the frame without its corrections, or press the picture in the plain look (Space). By sipkewoudstra.
- **Dark parts of a negative came out plain black** in frames the program makes darker (much sky over a dark street).
  Their shadows are kept now: such frames look a little lighter in the dark places, on every scanner. The others are as before.
- A white line at the end of a frame after the automatic crop, seen on an OpticFilm 8200i.
- Frames cut beside the picture when the holder lay more than 0.85 mm off its usual place along the film.
- Cmd+Q with a holder in the scanner and no scan open left the holder inside; the window now closes when it is out.
- A picture too large for a TIFF (4 GB) is refused in words.
- **A Mac that goes to sleep during a scan** (the lid closed, Sleep chosen) stops the scan first, as Stop does. A pass of
  a 135i cannot be ended where it is and goes on.
- **A scans folder in iCloud Drive could end the program in the middle of a scan**, with the holder inside: macOS took a file off
  the disk that the program was reading. While the scanner works such files are read in another way now, and one that is gone
  costs a piece of the live picture and not the scan. Settings › General and the top bar say when the scans folder is kept by
  iCloud Drive or another cloud service. Reported by sipkewoudstra.
- **New scans are kept in `OptiScan` in your home folder**, no longer in `Documents/OptiScan`: iCloud Drive and OneDrive may
  keep Documents. The scans made so far stay where they are; open them with Folder… in Scan › Scans, or choose the former
  folder again in Settings › General. Your settings and the calibration go along. A folder you chose yourself stays.
- Frames added to a scan or a preview: a full disk or a crash in the middle left a scan that looked whole and was not.
- A program killed in a run of frames leaves beside the passes already read what they are developed with. The app does
  not put them together by itself yet.
- JPEG files name their resolution, the scanner and this program.
- The Instagram export of a very grainy frame failed, and the rest of the export with it.
- **Passes of the frames: There and back, or Forward only** (Settings › General, Being tried). Forward only scans every frame
  in one direction and takes 15 to 40 seconds more a strip. It is for a scanner whose first frame after the turn comes out
  aside or turned, as one owner's 135i does (issue 26, by tsaijack). Not tried on a scanner yet; There and back stays the default.
- **Dust: an infrared mark beside a dark part of the picture repainted that part and left the speck.** A mark from the
  infrared picture now takes only what is lighter than the film around it (darker on a slide), and where nothing stands
  out under it the picture stays as it is: before, the whole brush was replaced. In an owner's 1800 dpi frame 40 % fewer
  pixels are replaced. Marks made by hand are repaired as before. Every kept repair is made again once.
- **Dust: a speck on even film is filled without the model**: a smooth surface through the film around it, with grain made
  up as this film's. Only the places with picture under them go to the model. A 3600 dpi test frame with 754 marks is
  repaired in 4.5 minutes where it took 8.5; an owner's 1800 dpi frame gains less (63 pieces for the model in place of 85),
  its dust lies on picture more often. On 1519 test places with the truth known such a fill lay as near to the truth as the
  model's, or nearer.
- **Dust: a second Repair after a few marks were changed asks the model only for the pieces around them**, not for most
  of the frame again, and what the model gave is kept every ten pieces, so a repair cut short goes on from there.
- **Dust: the page knows which marks a repair was made of.** It counted them, so a mark rubbed out and another made
  were taken for repaired. Changes are saved one after another, and Repair waits for the last one.
- **Dust: the keys work with any keyboard layout** (with a Russian one none of the letters did), Cmd+Z takes a change back
  and Shift+Z brings it again, one drag of Erase is one step of Undo, and a running repair says about how long it still takes.
- **Dust: marks from Redo from infrared that were rubbed out no longer come back** when Infrared capture is switched on later.
- Dust: the dust of a frame is found in its infrared picture about twice as quickly (the same marks), and an export of
  repaired frames no longer waits while another frame is repaired.

## 0.2.1 (2026-12-23)

An owner ran an OpticFilm 135i on Windows 11 with this program (0.2.0 with changes of their own): preview, six frames
with infrared, eject and the next strip went through. What they found is repaired here. This version itself has not run
on a scanner yet.

- **Windows: after a Preview or a Scan the page came up empty**, so no frame could be chosen or scanned. Found and first
  repaired by tsaijack.
- Windows: saving could fail with "PermissionError" while the file was open elsewhere; it is tried again for a moment.
- Windows: joining several exposures of a frame ended with "WinError 32".
- **OpticFilm 135i: frames cut to one side.** The window of the holder does not lie at the same place on every scanner. On
  one it is about 0.8 mm further over: its frames lost that much of the picture at one side and had the holder's
  bar at the other. The window is now looked for in every preview. A scan made before is cut anew with Cut > Find again.

## 0.2.0 (2026-12-22)

Two more scanners, as an experiment. The author has neither of them; what is sent to them has run on their owners'
scanners. Stay beside the scanner, and switch it off if it grinds or knocks, or if the motor does not stop.

- **OpticFilm 135i**: Connect, Preview, a scan of the strip frame by frame at 1800 or 3600 dpi, OptiScan, an infrared pass
  for the Dust window, Eject. Every step ran on one owner's scanner. Not in the app: 7200 dpi.
- **OpticFilm 8200i, SE and Ai**: the holder is pushed by hand and scanned a frame at a time, up to 7200 dpi, with
  infrared for the Dust window. Ran on two owners' scanners, the app on one. The motor is loud at exposures above 3; the
  app says so before the scan.
- **The app could stay at "Loading..." on macOS 26 and older** and show neither the preview nor the scan, though both were
  made and stored. Found on an owner's Mac; the repair has not been tried on macOS 26 yet. If you still see it, please
  tell us (Help > Report a Problem).
- The pictures in Scan and Cut and the strip in Edit were the mirror image of the frames in Edit and of the exported
  files. They lie the same way now.
- The preview and the strip in Edit keep the shape of the film, and the strip shows each frame at its own density.
- Reset frame keeps the frame turned as it was, and a DNG names the scanner that made it.
- Linux and Windows: the same program for the same scanners. On Windows the scanner's driver has to be changed first
  (docs/linux-windows.md). The builds have not run with a scanner yet.

## 0.1.3 (2026-12-20)

Nothing of this version has run on a scanner with this program yet: it was tried on recorded scans and on the model of
the scanner only.

- Edit: a double click on a slider, its name or its number puts it back to its default.
- Safer with a scan folder that came from someone else: text in its `scan.json` cannot become a part of the page, and a
  folder that holds a link to another place is not opened (the program names the link).
- Delete project deletes nothing when the scan's folder has been replaced by a link since it was opened.
- Show in Finder and Show Scans Folder select the folder in the Finder (in the Explorer on Windows) and never start it
  when it is an application; a double click goes inside.
- OpticFilm 135i: it still cannot scan with this program. Its own driver is being tried by owners with the Scanner Tester.

## 0.1.2 (2026-12-18)

None of this version has run on a scanner yet: it was tried on recorded scans and on the model of the scanner only.

- Faster everywhere, with the same pictures. A scan opens frame by frame instead of all at once; Edit shows a frame
  from a small picture first; in Cut a moved frame is made alone and the others stay; Dust shows a quick picture while
  the frame is developed; Export develops a frame once for all the formats ticked and its bar moves from the first
  second. Six frames in four formats: 86 s before, 38 s now.
- Work is no longer lost: a chain of frames ended by Stop, Eject or a failure keeps the frames already read; frames
  added to a scan of the same film keep their Cut windows, dust marks and a finished repair; Dust says when marks were
  not saved; Trim asks before it drops frames set by hand; Reset frame and Copy to all frames are taken back by a
  second click.
- Stop during the preview of a strip brings the holder home (it stayed inside).
- Slide film: the contrast of an exported file is the one on the screen (0.5 to 0.9 gave the same file).
- Cut waits while an export or a dust repair runs.
- Holders: Auto, Strip, Panorama or Slides beside Frames in the Scan panel; the frames are found by the picture, so
  panorama and slide holders take frames of any length. Cut has Split and Merge with next.
- Frames as linear negatives for other programs (the NegPy backend).
- OpticFilm 135i: recognised and named in the Scan panel, and its infrared picture marks dust in the Dust window. It
  still cannot scan with this program.
- Windows: the application starts when its downloaded libraries are blocked. Menus: Show Scans Folder is in Edit.
  Hints wait for the pointer to rest a second.

## 0.1.1 (2026-12-14)

- Experimental builds for Linux (x86_64) and Windows (x64), made on GitHub. They start; nobody has run a scanner
  with them yet. Linux needs a udev rule (`install.sh` writes it), Windows the WinUSB driver (Zadig):
  docs/linux-windows.md.
- The dialogs to choose a folder, Show in the file manager, the log and the settings work on all three systems.
- Help › Open Source Licences lists what each build carries.

## 0.1.0 (2026-12-13)

The first release of the Mac application.

- The scanner without Plustek's software: connect, a preview of the strip in about 24 seconds, scans frame by frame
  at 1800, 3600 or 7200 dpi with an exposure of its own for every frame, extra passes over a frame joined into one
  with less noise (OptiScan), eject.
- The holder moves back and forth: a scan starts from wherever the holder stands, and a single frame can be scanned
  again without the whole strip.
- Both rows of the sensor are read, which Plustek's program never does.
- Four windows after the scan: Cut (where the frames are), Edit (colour by choosing among variants, tone, detail),
  Dust (marked by hand, repaired), Export (TIFF, DNG, JPEG).
- Colour negative, black and white and slide film.
- Help › Check for Updates and Help › Report a Problem; a log in `~/Library/Logs/OptiScan 135`.
- Help › Open Source Licences: the licences of everything the application carries (THIRD_PARTY_NOTICES.md).
- Install with Homebrew: `brew install --cask sasha-nordiclab/optiscan/optiscan-135`.

Known limits: the OpticFilm 135 only (the 135i is recognised and refused), Apple silicon, macOS 14 or newer; the
application is not signed with an Apple Developer ID.
