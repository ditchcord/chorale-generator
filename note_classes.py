from misc_data_classes import *
from interval_classes import *

import copy
from functools import total_ordering # supplies missing greater than functions

########
#CLASSES
########

class NoOctaveNote(): # Mutable because no calculated attributes
    letters = 'CDEFGAB'
    semisFromC = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
    
    def __init__(self, letter: str, accidental: int):  
        # -- basic attributes (2)
        self.letter = letter # 'C'
        self.accidental = accidental # <0: flat, 0: natural, >0: sharp
    
    def acciString(self): # natural: '' sharp: '#' double-flat: 'bb' (used for __str__)
        if self.accidental == 0:
            return ''
        elif self.accidental < 0:
            return 'b'*abs(self.accidental)
        else:
            return '#'*abs(self.accidental)
    
    # input a NoOctaveNote and get back the list of Notes (with octave) that are within the range
    # NoOctaveNote('A',0), Ranges.rangeDict[0] (soprano)
    def getNotesWithinRange(self, noteRange: range):  
        lowerBound = min(noteRange)
        higherBound = max(noteRange)
        guessNote = Note(self.letter, self.accidental, 0) # 0th octave should be low enough
        
        # move guessNote up and append to result list if its within bounds
        result = []
        while guessNote <= higherBound:
            if lowerBound <= guessNote <= higherBound:
                result.append(copy.copy(guessNote))
            guessNote.octave += 1
            guessNote.update()
        return result
    
    def __str__(self): # Ab
        return f'{self.letter}{self.acciString()}'

    def __repr__(self): # Note('A', -1)
        return f"NoOctaveNote('{self.letter}',{self.accidental})"
    
    # equal with NoOctaveNote or Note if same letter & accidental
    def __eq__(self, other):
        if isinstance(other, NoOctaveNote):
            return str(self) == str(other)
        if isinstance(other, Note):
            return (self.letter == other.letter) and (self.accidental == other.accidental)
        return False
    
    def __hash__(self):
        return hash(str(self))
    
    def __add__(self, other: Interval):
        # do all calculations with a real Note so that accidental and absPitch will work
        noteWithOctave = Note(self.letter, self.accidental, 0)
        
        # letter
        currLetterIndex = Note.letters.index(noteWithOctave.letter) # int
        lettSteps = other.letterSteps # int
        newLetterIndex = (currLetterIndex + lettSteps) % len(Note.letters)
        newLetter = Note.letters[newLetterIndex]
        
        # octave
        # increment octave if alphabet looped over
        if len(Note.letters) <= currLetterIndex + lettSteps:
            newOctave = (noteWithOctave.octave + 1) 
        else: newOctave = noteWithOctave.octave
        
        # accidental
        # get the absPitch of the new note before adjusting accidental and find the discrepancy
        noteBeforeAccidental = Note(newLetter, noteWithOctave.accidental, newOctave)
        acciDelta = (noteWithOctave.absPitch + other.steps) - noteBeforeAccidental.absPitch
        newAccidental = noteWithOctave.accidental + acciDelta
        
        return NoOctaveNote(newLetter, newAccidental)

@total_ordering # supplies missing greater than functions
class Note(NoOctaveNote): # ALWAYS run updateNote() after editing basic attributes
    def __init__(self, letter: str, accidental: int, octave: int):
        # -- basic attributes (3)
        self.letter: str = letter # {'C','D','E','F','G','A','B'}
        self.accidental: int = accidental # <0: flat, 0: natural, >0: sharp
        self.octave: int = octave

        # calculated attributes (2)
        # self.absPitch (semitones from C-1)
        # self.repr
        self.update()
    
    # run every time a basic attribute changes
    def update(self):
        self.absPitch = 12 + self.octave*12 + Note.semisFromC[self.letter] + self.accidental
        self.repr = f"Note('{self.letter}',{self.accidental},{self.octave})"
    
    # how many pixels away from C4 is this note? (staff notes rendering)
    def getNoteOffsetY(self, staffLineSpacingHalf: int):
        dOctave = self.octave - 4
        dLetter = Note.letters.index(self.letter) # same as currLetterIndex
        dSpaces = (dOctave * 7) + dLetter
        return -(staffLineSpacingHalf * dSpaces)
    
    def __str__(self): # Ab4
        return f'{self.letter}{self.acciString()}{self.octave}'

    def __repr__(self): # Note('A', -1, 4)
        return self.repr
    
    # equal with Note if same absPitch
    # equal with NoOctaveNote if same letter & accidental
    # equal with int if absPitch is that int
    def __eq__(self, other): 
        if isinstance(other, Note):
            return self.absPitch == other.absPitch
        if isinstance(other, NoOctaveNote):
            return (self.letter == other.letter) and (self.accidental == other.accidental)
        elif isinstance(other, int):
            return self.absPitch == other
        else: return False
    
    # compare absPitch with other Note or absPitch int
    def __lt__(self, other):
        if isinstance(other, Note):
            return self.absPitch < other.absPitch
        elif isinstance(other, int):
            return self.absPitch < other
        else: raise TypeError('can only compare Note to a Note or absPitch')
    
    def __add__(self, other: Interval):
        if not isinstance(other, Interval):
            raise TypeError('can only add Interval object to a Note')
    
        # letter
        currLetterIndex = Note.letters.index(self.letter) # int
        lettSteps = other.letterSteps # int
        newLetterIndex = (currLetterIndex + lettSteps) % len(Note.letters)
        newLetter = Note.letters[newLetterIndex]
        
        # octave
        # increment octave if alphabet looped over
        if len(Note.letters) <= currLetterIndex + lettSteps:
            newOctave = (self.octave + 1) 
        else: newOctave = self.octave
        
        # accidental
        # get the absPitch of the new note before adjusting accidental and find the discrepancy
        noteBeforeAccidental = Note(newLetter, self.accidental, newOctave)
        acciDelta = (self.absPitch + other.steps) - noteBeforeAccidental.absPitch
        newAccidental = self.accidental + acciDelta
        return Note(newLetter, newAccidental, newOctave)
    
    def __hash__(self): # doesn't get inherited?
        return hash(repr(self))

# data class
class Ranges:
    rangeDict = {0: range(Note('C',0,4).absPitch, Note('A',0,5).absPitch+1), # S: C4-A5
                 1: range(Note('G',0,3).absPitch, Note('E',0,5).absPitch+1), # A: G3-E5
                 2: range(Note('C',0,3).absPitch, Note('A',0,4).absPitch+1), # T: C3-A4
                 3: range(Note('E',0,2).absPitch, Note('C',0,4).absPitch+1)} # B: E2-C4

# data class
class RelativeScales: 
    # relativeScale is a list LUT of scale degree definitions based on interval from the tonic
    # {mode : relativeScale}
    relativeScaleDict = {
        'major' : [Intervals.P1,Intervals.M2,Intervals.M3,Intervals.P4,Intervals.P5,Intervals.M6,Intervals.M7],
        'minorHarmonic' : [Intervals.P1,Intervals.M2,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.m6,Intervals.M7],
        'minorMelodicAscending' : [Intervals.P1,Intervals.M2,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.M6,Intervals.M7],
        
        'dorian' : [Intervals.P1,Intervals.M2,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.M6,Intervals.m7],
        'phrygian' : [Intervals.P1,Intervals.m2,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.m6,Intervals.m7],
        'lydian' : [Intervals.P1,Intervals.M2,Intervals.M3,Intervals.A4,Intervals.P5,Intervals.M6,Intervals.M7],
        'mixolydian' : [Intervals.P1,Intervals.M2,Intervals.M3,Intervals.P4,Intervals.P5,Intervals.M6,Intervals.m7],
        'aeolian' : [Intervals.P1,Intervals.M2,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.m6,Intervals.m7],
        'locrian' : [None,Intervals.P1,Intervals.m2,Intervals.M3,Intervals.P4,Intervals.d5,Intervals.m6,Intervals.m7],

        'majorPentatonic' : [Intervals.P1,Intervals.M2,Intervals.M3,Intervals.P5,Intervals.M6],
        'minorPentatonic' : [Intervals.P1,Intervals.m3,Intervals.P4,Intervals.P5,Intervals.m7],

        'wholeTone' : [Intervals.P1,Intervals.M2,Intervals.M3,Intervals.A4,Intervals.A5,Intervals.A6],
    }

    # extra characters appended to key sig label
    AppendToKeySigLabelDict = {
        'major' : '',
        'minorHarmonic' : 'm',
        'minorMelodicAscending' : 'm-asc',
        
        'dorian' : '-dor',
        'phrygian' : '-phr',
        'lydian' : '-lyd',
        'mixolydian' : '-mix',
        'aeolian' : '-aeo',
        'locrian' : '-loc',

        'majorPentatonic' : '-5',
        'minorPentatonic' : 'm-5',

        'wholeTone' : '-WT',
    }

class KeySig: # DO NOT MUTATE KegSig objects
    orderOfSharps = ['F','C','G','D','A','E','B']
    orderOfFlats = ['B','E','A','D','G','C','F']
    orderOfSharpsSizes = {None:0,'F':1,'C':2,'G':3,'D':4,'A':5,'E':6,'B':7}
    orderOfFlatsSizes = {None:0,'B':1,'E':2,'A':3,'D':4,'G':5,'C':6,'F':7}

    def __init__(self, tonic: NoOctaveNote, mode: str):
        # -- basic attributes (2)
        self.tonic = tonic
        self.mode = mode # any mode (dict key) in Scales.scalesDict

        # -- calculated attributes (2)
        # (1) self.scale - list of NoOctaveNotes in scale degree order [NoOctaveNote(C,0),NoOctaveNote(D,0)...]
        self.scale: list[NoOctaveNote] = []
        # get the relativeScale for the chosen mode
        relativeScale: list[Interval] = RelativeScales.relativeScaleDict[mode]

        scaleDegree = -1
        for interval in relativeScale:
            scaleDegree += 1
            noOctaveNote = self.tonic + interval # tonic + interval to get x scale degree note
            # add noOctaveNote to self.scale
            self.scale.append(noOctaveNote)

        # (2) self.fifths - number of sharps/flats to be rendered in the key sig (negative is flat)
        # accidental type that appears most in scale will be the chosen one
        # only accidentals up to the first gap in circle of fifths will be added
        # eg. FCGDE --> FCGD (because A is missing)
        
        # find which accidental type has the most occurances
        flats: list[str] = []
        sharps: list[str] = []
        for note in self.scale:
            if 0 < note.accidental:
                print('a')
                sharps.extend([note.letter for _ in range(note.accidental)])
            elif note.accidental < 0:
                flats.extend([note.letter for _ in range(abs(note.accidental))])
                print('b')
        if len(flats) < len(sharps):
            sign = 1
            sizes = KeySig.orderOfSharpsSizes
        else: 
            sign = -1
            sizes = KeySig.orderOfFlatsSizes
        print(flats)
        print(sharps)
        print(sign, sizes)

        # get the note in the scale with the highest accidental value 
        largestLetter = 0
        largestAccidental = 0
        for currentNote in self.scale:
            if currentNote.accidental * sign < 0: # skip note if it has the accidental that is less common
                continue
            if (largestAccidental < abs(currentNote.accidental) or 
                (largestAccidental == abs(currentNote.accidental)) and (largestLetter < sizes[currentNote.letter])):
                largestLetter = sizes[currentNote.letter]
                largestAccidental = abs(currentNote.accidental)
                largestNote = currentNote
        print(largestLetter, largestAccidental, largestNote)
        
        # calculate number of fifths
        if largestAccidental == 0: 
            self.fifths = 0
        else:
            self.fifths = sign * (7 * (largestAccidental-1) + largestLetter)
        print(self.scale, self.fifths)

    def __str__(self):
        letter = self.tonic.letter
        appendix = RelativeScales.AppendToKeySigLabelDict[self.mode]
        return f'{letter}{self.tonic.acciString()}{appendix}'
    
    def __repr__(self):
        return f"KeySig({repr(self.tonic)},'{self.mode}')"
    
    def __hash__(self):
        return hash(repr(self))
    
    # when there's no chord defined, add note candidates have all notes available
    # return a list of Note objects
    def getAllDiatonicNotesWithinRange(self, noteRange: range):
        # get lowest diatonic note that is in range
        scale = copy.copy(self.scale)
        result = []
        guessNote = None
        guessOctave = 0
        while (guessNote is None) or (guessNote <= max(noteRange)):
            for scaleDegree in range(7): # 0-6
                guessNote = Note(self.scale[scaleDegree].letter, self.scale[scaleDegree].accidental, guessOctave) 
                if min(noteRange) <= guessNote <= max(noteRange):
                    result.append(guessNote)
            guessOctave += 1
        return result

class Chord: # DO NOT MUTATE Chord objects (except in voicedChord updateInversion())
    def __init__(self, root: NoOctaveNote, style: str, inversion: int):
        # -- basic attributes (3)
        self.root = root # NoOctaveNote object (along with third, fifth, seventh, bass)
        self.style = style # 'Mm7','m7','m7b5' etc.
        self.inversion = inversion # 0,1,2,3

        # -- calculated attributes (4)
        # self.third, self.fifth
        # lookup the interval in the dictionary and add it to the note
        self.third = self.root + Intervals.intervalLUT[self.style][3] 
        self.fifth = self.root + Intervals.intervalLUT[self.style][5]
        
        # self.seventh
        if self.style in ChordStyles.sevenths:
            self.seventh = self.root + Intervals.intervalLUT[self.style][7]
        else:
            self.seventh = None
        
        # self.bass
        components = [self.root, self.third, self.fifth, self.seventh]
        self.bass = components[self.inversion]

    def __str__(self): # Cdim7-2
        return f'{self.root}{self.style}-{self.inversion}'

    def __repr__(self):
        return f"Chord({repr(self.root)},'{self.style}',{self.inversion})"
    
    def __hash__(self):
        return hash(repr(self))

    def printNotesInChord(self):
        print(f'bass:{self.bass}, root:{self.root}, 3rd:{self.third}, 5th:{self.fifth}, 7th:{self.seventh}')
    
    # take in a Chord eg. Chord(NoOctaveNote('C',0),'m',0)
    # output a RelativeChord object eg. RelativeChord(1,'M',0)
    def chordToRelativeChord(self, keySig: KeySig):
        # search the scale dictionary until the root is found
        foundScaleDegree = None
        for scaleDegree in keySig.scale:
            if keySig.scale[scaleDegree] == self.root:
                foundScaleDegree = scaleDegree
                break
        if foundScaleDegree == None:
            raise ValueError('chord root not found in the scale')
        return RelativeChord(foundScaleDegree, self.style, self.inversion)

class RelativeChord: # ALWAYS run update() when editing basic attributes
    def __init__(self, scaleDegree: int, style: str, inversion: int, accidental: int=0):
        # -- basic attributes (4)
        self.scaleDegree = scaleDegree
        self.style = style
        self.inversion = inversion
        self.accidental = accidental

        # -- calculated attributes (2)
        # self.repr
        # self.numeral
        self.update()

    def update(self):
        self.updateRepr()
        self.updateNumeral()

    def updateRepr(self):
        if self.accidental == 0:
            self.repr = f'RelativeChord({self.scaleDegree},{self.style},{self.inversion})'
        else:
            self.repr = f'RelativeChord({self.scaleDegree},{self.style},{self.inversion},{self.accidental})'

    # eg. RelativeChord(5,'Mm7',1) --> ('V','65')
    # eg. RelativeChord(2,'M',1,-1) --> ('bII','6')
    def updateNumeral(self):
        # accidental (if applicable)
        if self.accidental < 0:
            acciString = 'b' * abs(self.accidental)
        elif 0 < self.accidental:
            acciString = '#' * self.accidental
        else: acciString = ''
        # numeral
        numeral = Numerals.numeralsLUT[self.scaleDegree]
        if self.style in ChordStyles.minorChords: numeral = numeral.lower()
        # dim sign °
        if self.style in ['dim', 'dim7']:
            dim = '°'
        elif self.style == 'm7b5':
            dim = 'ø'
        else: dim = ''
        # inversion
        if '7' in self.style: inversion = Numerals.seventhInversionsLUT[self.inversion]
        else: inversion: str = Numerals.triadInversionsLUT[self.inversion]
        self.numeral: tuple = f'{acciString}{numeral}{dim}', inversion

    # take in a KeySig and RelativeChord object, return a Chord object
    def relativeChordToChord(self, keySig: KeySig):
        root: NoOctaveNote = copy.copy(keySig.scale[self.scaleDegree])
        root.accidental += self.accidental # add extra accidental if applicable
        return Chord(root, self.style, self.inversion)
    
    def __str__(self):
        if self.numeral[1] == '': # no inversion label
            return self.numeral[0]
        return '-'.join(self.numeral) # 'bII-6'
    
    def __repr__(self):
        return self.repr
    
    def __hash__(self):
        return hash(repr(self))
    
# ALWAYS run updateSatbList() if only sop,alto,ten changed or bass octave changed
# ALWAYS run updateChord() after keySig or relativeChord changed
# run updateInversion() instead of updateSatbList() if bass note letter/accidental changed
class VoicedChord:
    def __init__(self, soprano: Note | None = None, 
                       alto: Note | None = None, 
                       tenor: Note | None = None, 
                       bass: Note | None = None, 
                       relativeChord: RelativeChord | None = None, 
                       keySig: KeySig | None = None):
        # -- basic attributes (6)
        self.soprano = soprano
        self.alto = alto
        self.tenor = tenor
        self.bass = bass
        self.relativeChord = relativeChord
        self.keySig = keySig

        # -- calculated attributes (2)
        # self.satbList [s,a,t,b]
        # self.chord (Chord object)
        self.updateSatbList()
        self.updateChord()

    def updateSatbList(self):
        self.satbList = [self.soprano, self.alto, self.tenor, self.bass]

    # also updates self.satbList
    def updateInversion(self):
        self.updateSatbList()

        # get noOctaveNote version of self.bass and set the self.chord.bass to it
        self.chord.bass = NoOctaveNote(self.bass.letter, self.bass.accidental)
        # update the inversion in the chord and relativeChord
        components = [self.chord.root, self.chord.third, self.chord.fifth, self.chord.seventh]
        inversion = components.index(self.chord.bass)
        self.chord.inversion = inversion
        self.relativeChord.inversion = inversion
        self.relativeChord.update()

    def updateChord(self):
        if self.relativeChord is None:
            self.chord = None
        else:
            self.chord = self.relativeChord.relativeChordToChord(self.keySig)

    def isI64(self):
        if self.keySig is None: return None
        elif ((self.keySig.mode == 'M') and (self.relativeChord == RelativeChord(1,'M',2)) or
            (self.keySig.mode == 'm') and (self.relativeChord == RelativeChord(1,'m',2))):
            return True
        else:
            return False

    def __repr__(self):
        return f'VoicedChord({repr(self.soprano)},{repr(self.alto)},{repr(self.tenor)},{repr(self.bass)},\
{repr(self.relativeChord)},{repr(self.keySig)}'
    
    def __hash__(self):
        return hash(repr(self))

# -------------
def test():
    pass

if __name__ == '__main__':
    test()