from cmu_cpcs_utils import prettyPrint

from note_classes import *

class Staff: # DO NOT MUTATE ATTRIBUTES DIRECTLY (except self.staff in the solve() function)
    def __init__(self, beats):
        if not isinstance(beats, int): raise TypeError('beats must be int object')
        
        # -- basic attributes (1)
        self.beats = beats
        
        # -- calculated attributes (2)
        # list of VoicedChord objects
        self.staff = [VoicedChord() for _ in range(self.beats)]
        
        # 2d list, each row [S,A,T,B]
        # each list item is tuple (cx, cy) or (None, None) if empty
        self.staffNotePositions = [[(None, None)]*4 for _ in range(self.beats)]

    def __str__(self):
        return 'printing Staff object not implemented. do prettyPrint(staff.staff) instead'
    
    def __repr__(self):
        print(f'Staff({self.beats})')

    def addNote(self, beat: int, note: Note, app):
        if app.hoveringRegionY == 'treble':
            if (self.staff[beat].soprano is not None or # soprano exists or
                note.absPitch not in Ranges.rangeDict[0]): # note not in soprano range
                self.staff[beat].alto = note
            else: # no soprano yet, note in soprano range
                self.staff[beat].soprano = note        

        else: # bass clef
            if (self.staff[beat].bass is not None or # bass exists or
                note.absPitch not in Ranges.rangeDict[3]): # note not in bass range
                self.staff[beat].tenor = note
            else: # no bass yet, note in bass range
                self.staff[beat].bass = note
        self.staff[beat].updateSatbList()
            
        # exchange voices if voice crossing detected
        if (None not in self.staff[beat].satbList[0:2] and # sop-alto
            self.staff[beat].soprano.absPitch < self.staff[beat].alto.absPitch):
            self.staff[beat].soprano, self.staff[beat].alto = self.staff[beat].alto, self.staff[beat].soprano
        if (None not in self.staff[beat].satbList[2:4] and # tenor-bass
            self.staff[beat].tenor.absPitch < self.staff[beat].bass.absPitch):
            self.staff[beat].tenor, self.staff[beat].bass = self.staff[beat].bass, self.staff[beat].tenor

        # update bass inversion if bass note changed
        if None not in [self.staff[beat].relativeChord, self.staff[beat].bass]:
            self.staff[beat].updateInversion()

        self.staff[beat].updateSatbList()
        self.updateNotePositions(app)
    
    def removeNote(self, beat: int, index: int):
        match index:
            case 0:
                self.staff[beat].soprano = None
            case 1:
                self.staff[beat].alto = None
            case 2:
                self.staff[beat].tenor = None
            case 3:
                self.staff[beat].bass = None

        self.staff[beat].updateSatbList()
        self.staffNotePositions[beat][index] = [None, None]

    # run in place (return None)
    def addBeat(self):
        self.beats += 1
        self.staff.append(VoicedChord())
        self.staffNotePositions.append([[None,None]]*4)

    # run in place (return None)
    def removeBeat(self):
        if 1 < self.beats:
            self.beats -= 1
            self.staff.pop()
            self.staffNotePositions.pop()

    # return index of first beat with some empty value, otherwise None if full staff
    def getCurrBeat(self, missingChordsOnly=False): 
        for beat in range(self.beats):
            if self.staff[beat].relativeChord is None: # missing chord
                return beat
            if (missingChordsOnly == False) and (None in self.staff[beat].satbList): # missing notes
                return beat
        return None

    def clearAll(self):
        # maintain current no. of beats
        self.staff = [VoicedChord() for _ in range(self.beats)]
        self.staffNotePositions = [[[None, None]]*4 for _ in range(self.beats)]
    
    def clearNotes(self):
        for beat in range(self.beats):
            self.staff[beat].soprano = None
            self.staff[beat].alto = None
            self.staff[beat].tenor = None
            self.staff[beat].bass = None
            self.staff[beat].updateSatbList()
        self.staffNotePositions = [[[None, None]]*4 for _ in range(self.beats)]

    def clearChords(self):
        for beat in range(self.beats):
            self.staff[beat].relativeChord = None
            self.staff[beat].keySig = None
            self.staff[beat].updateChord()

    # call this after solving
    def updateNotePositions(self, app):
        for beat in range(self.beats):
            for voice in range(4): # 0 1 2 3
                if self.staff[beat].satbList[voice] is not None:
                    offsetY = self.staff[beat].satbList[voice].getNoteOffsetY(app.staffLineSpacingHalf)
                    cx = app.firstBeatX+(app.beatSpacingX*beat)
                    cy = app.trebleC4PosY+offsetY if voice in [0,1] else app.bassC4PosY+offsetY
                    app.staff.staffNotePositions[beat][voice] = [cx, cy]

    def offsetNotePositions(self, pixels, direction):
        for beat in range(self.beats):
            for voice in range(4):
                if self.staffNotePositions[beat][voice][0] != None:
                    self.staffNotePositions[beat][voice][0] += pixels*direction

    # get candidates for specified voices
    # eg. [0,2,3] --> soprano, tenor, bass
    # return a dictionary mapping voice to list of candidates
    # eg. {0:[Note,Note,Note],2:[...],3:[...]}
    @staticmethod
    def getSatbCandidates(chord: Chord, voices: list[int], restrictedBass=True):
        voices = copy.copy(voices)

        if chord.seventh is None: iterations = [chord.root, chord.third, chord.fifth]
        else: iterations = [chord.root, chord.third, chord.fifth, chord.seventh]

        result = dict()
        if (restrictedBass == True) and (3 in voices):
            # only add bass notes as bass candidates (determined by chord inversion)
            result[3] = chord.bass.getNotesWithinRange(Ranges.rangeDict[3])
            voices.remove(3) # remove bass to ensure the next loop doesn't apply to it
        
        for voice in voices:
            result[voice] = []
            for note in iterations:
                result[voice].extend(note.getNotesWithinRange(Ranges.rangeDict[voice]))
        return result

# ------------
def test():
    pass

if __name__ == '__main__':
    test()