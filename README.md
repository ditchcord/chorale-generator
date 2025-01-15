## 4_part-writer by Jwells uh huh

### Generate amazing 4 part chorale sheet music with a single click!
- Music is rendered in a grand staff!
- Music follows 17-19th century voice leading rules!
- Add or remove notes by clicking!
- Change the duration of the music (number of beats) with a key press!
- Use arrow keys to scroll through long music!

---

### Dependencies:
- python 3.10+
- cmu_graphics

---
 
### Instructions:
0. Run by opening main.py using python3 in the same working directory

1. Click 'Generate Music' to create a chord progression and a full staff of voiced chords

2. Click on notes to remove them

3. Missing notes on the staff can be replaced by clicking on translucent note heads
    - you can also replace missing notes by clicking 'Generate Music' again

4. press '-' or '=' key to decrease or increase the number of beats in the staff
    - when the score gets long, resize the window or press 'left' or 'right' arrow keys to scroll horizontally

5. use buttons on the bottom left to choose a new key signature
    - warning: this will generate a new chord progression and delete all notes on the staff

---

### Feature development progress

- [x] Generate 4 part music
- [x] Add and remove generated notes
- [x] Export MIDI
- [x] Add diatonic notes on beats without an assigned chord
- [x] Major modes included in available key signatures
- [ ] Change a beat's assigned chord
- [ ] Change generator allowed chords
- [ ] Change generator voice leading rules
- [ ] Export MusicXML
- [ ] Changing key and pivot chord modulation
- [ ] Port to JS for accessible web frontend version

---

### External Content

- Images from MuseScore 4 Leland music font
- Mi
- cmu_csps_utils (for 2d list print debugging)

---

**ALL RIGHTS RESERVED - NO PERMISSION IS GIVEN TO DISTRIBUTE OR SELL THIS SOFTWARE NOR MODIFIED VERSIONS OF IT**