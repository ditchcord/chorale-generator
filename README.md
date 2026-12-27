# chorale-generator

### Generate amazing 4 part chorale sheet music with a single click!

## Features
- Music is rendered in a grand staff!
- Music follows 17-19th century voice leading rules!
- Add or remove notes by clicking!
- Change the duration of the music (number of beats) with a key press!
- Use arrow keys to scroll through long music!

## Dependencies
- python 3.10+
- cmu_graphics
 
## Quick Start
1. Install Python 3.10 or newer
2. Do **pip install cmu_graphics** in your terminal
3. Run main.py
4. Click 'Generate Music' to create a chord progression and a full staff of voiced chords
5. Click on notes to remove them
6. Missing notes on the staff can be replaced by clicking on translucent note heads
    - you can also replace missing notes by clicking 'Generate Music' again
7. press '-' or '=' key to decrease or increase the number of beats in the staff
    - when the score gets long, resize the window or press 'left' or 'right' arrow keys to scroll horizontally

8. use buttons on the bottom left to choose a new key signature
    - warning: this will generate a new chord progression and delete all notes on the staff

## Feature development progress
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

## External Content
- Images from MuseScore 4 Leland music font
- MidiFile.py by Mark Conway Wirt
- cmu_csps_utils (for 2d list print debugging) by CMU CS Prep School

#

--Copyright notice does not apply to aforementioned external content--

Copyright (c) 2025 Jason H. Wells

MOST RIGHTS RESERVED - DISTRIBUTION PROHIBITED

Permission is hereby granted, free of charge, to any person 
obtaining a copy of this software and associated documentation 
files (the "Software"), to use, modify, or merge the Software on 
their personal computer. The following rights are reserved: To 
publish, distribute, sublicense, and/or sell copies of the 
Software or modified versions of the Software, including 
anything merged with the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, 
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES 
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND 
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT 
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, 
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING 
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR 
OTHER DEALINGS IN THE SOFTWARE.