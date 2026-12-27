# graphics engine
from cmu_graphics import * 

# local dependencies
from note_classes import *
from staff_class import *
from ui_classes import *
from RelativeChords_data_class import RelativeChords
from MidiFile import * # midi export
from cmu_cpcs_utils import prettyPrint # 2d list printing

# built-in modules
import copy
from random import shuffle # randomize chord candidates and satb candidates
from time import time # frame times for graphics DEBUG
from datetime import datetime # timestamp for midi export
from PIL import Image # for cmu_graphics image support

def test():
    pass

def singleChordLegalityChecks(voicedChord: VoicedChord):
    # checking note doublings
    # triad --> min. 1 third, min. 1 root, 1 leading tone
    if voicedChord.chord.seventh is None:
        root, rootCount = voicedChord.chord.root, 0
        third, thirdCount = voicedChord.chord.third, 0
        noOctaveLeadingTone, leadingToneCount = voicedChord.keySig.scale[7], 0
        for note in voicedChord.satbList:
            if note == root: rootCount += 1
            elif note == third:  thirdCount += 1
            if note == noOctaveLeadingTone: leadingToneCount += 1
        if (thirdCount == 0) or (rootCount == 0) or (1 < leadingToneCount):
            return False
    # seventh --> ditto, 1 seventh
    else: 
        root, rootCount = voicedChord.chord.root, 0
        third, thirdCount = voicedChord.chord.third, 0
        noOctaveLeadingTone, leadingToneCount = voicedChord.keySig.scale[7], 0
        seventh, seventhCount = voicedChord.chord.seventh, 0
        for note in voicedChord.satbList:
            if note == root: rootCount += 1
            elif note == third:  thirdCount += 1
            if note == noOctaveLeadingTone: leadingToneCount += 1
            if note == seventh: seventhCount += 1
        if (thirdCount == 0) or (rootCount == 0) or (1 < leadingToneCount) or (seventhCount != 1):
            return False

    # no voice crossings
    if not (voicedChord.soprano > voicedChord.alto > voicedChord.tenor > voicedChord.bass):
        return False

    # tenor-alto, alto-soprano max 1 octave apart
    if ((12 < voicedChord.alto.absPitch - voicedChord.tenor.absPitch) or 
        (12 < voicedChord.soprano.absPitch - voicedChord.alto.absPitch)): 
        return False
    return True # passed all

# dualChordLegalityChecks helper
def voicePairChecks(prevNote: Note, note: Note, voice: int, prevVoicedChord: VoicedChord):
    noOctaveLeadingTone: NoOctaveNote = prevVoicedChord.keySig.scale[7]

    # sevenths have to resolve stepwise downwards
    if prevNote == prevVoicedChord.chord.seventh:
        seventh = prevNote
        resolution = note
        if resolution.absPitch - seventh.absPitch not in [-1,-2]:
            return False

    if voice in [0,3]: # soprano and bass checks
        # no leaps bigger than perfect fifth for outer voices
        if 7 < abs(prevNote.absPitch - note.absPitch):
            return False
        # leading tone in soprano or bass have to resolve stepwise upwards
        if prevNote == noOctaveLeadingTone:
            leadingTone, resolution = prevNote, note
            if leadingTone + I.m2 != resolution:
                return False

    elif voice in [1,2]: # alto and tenor checks
        # no leaps bigger than major third for inner voices
        if 4 < abs(prevNote.absPitch - note.absPitch):
            return False
        
    return True # passed all checks

def dualChordLegalityChecks(voicedChord: VoicedChord, prevVoicedChord: VoicedChord): 
    #cache 
    voicedChordSatbList = voicedChord.satbList
    prevVoicedChordSatbList = prevVoicedChord.satbList
    
    # no parallel octaves or fifths
    voicePairs8vaApart = set() # eg. {(0,3),(1,4)} (sop & tenor, alto & bass)
    voicePairs5thApart = set()
    prevVoicePairs8vaApart = set()
    prevVoicePairs5thApart = set()
    for voice1 in range(3): # 0,1,2
        for voice2 in range(voice1+1, 4): # 1,2,3  2,3  3
            # current voice
            if 12 == abs(voicedChordSatbList[voice1].absPitch - voicedChordSatbList[voice2].absPitch):
                voicePairs8vaApart.add((voice1,voice2))
            if 7 == abs(voicedChordSatbList[voice1].absPitch - voicedChordSatbList[voice2].absPitch):
                voicePairs5thApart.add((voice1,voice2))
            # previous voice
            if 12 == abs(prevVoicedChordSatbList[voice1].absPitch - prevVoicedChordSatbList[voice2].absPitch):
                prevVoicePairs8vaApart.add((voice1,voice2))
            if 7 == abs(prevVoicedChordSatbList[voice1].absPitch - prevVoicedChordSatbList[voice2].absPitch):
                prevVoicePairs5thApart.add((voice1,voice2))
    if voicePairs8vaApart & prevVoicePairs8vaApart != set(): # check for intersections
        return False
    if voicePairs5thApart & prevVoicePairs5thApart != set():
        return False
    
    # loop through every voice pair
    if prevVoicedChord.chord.style in ChordStyles.dimChords: # extra checks for dim chords
        for prevNote, note, i  in zip(prevVoicedChordSatbList, voicedChordSatbList, [0,1,2,3]):
            if not voicePairChecks(prevNote, note, i, prevVoicedChord): 
                return False

            # fifths in diminished chords have to resolve stepwise DOWNWARDS
            if prevNote == prevVoicedChord.chord.fifth:
                fifth, resolution = prevNote, note
                if (fifth.absPitch - resolution.absPitch) not in [0,1,2]:
                    return False
            # thirds in diminished chords have to resolve stepwise in ANY direction
            if prevNote == prevVoicedChord.chord.third:
                fifth, resolution = prevNote, note
                if 2 < abs(fifth.absPitch - resolution.absPitch):
                    return False
    
    else:
        for prevNote, note, voice in zip(prevVoicedChordSatbList, voicedChordSatbList, [0,1,2,3]):
            if not voicePairChecks(prevNote, note, voice, prevVoicedChord): return False
    
    # BASS in 6/4 chords (except I6/4) have to be approached by step or unison (to support pedal and passing 6/4)
    # if it's a I6/4, ignore until the triChordLegalityChecks
    # triChordLegalityChecks will confirm whether a pedal or passing 6/4 has occurred or if a valid cad64 is made
    if ((voicedChord.relativeChord.inversion == 2) and
        (voicedChord.chord.seventh is None) and 
        (not voicedChord.isI64())):
        if 2 < abs(prevVoicedChord.bass.absPitch - voicedChord.bass.absPitch):
            return False
    
    return True # passed all

def triChordLegalityChecks(voicedChord: VoicedChord, prevVoicedChord: VoicedChord, prevPrevVoicedChord: VoicedChord):
    # if prevVoicedChord is a 6/4 chord, check if its either passing, pedal, or cad6/4
    # bass moving up or down stepwise --> passing
    # bass is constant --> pedal
    # chord after I6/4 is V or V7 chord --> cad6/4
    if ((prevVoicedChord.relativeChord.inversion == 2) and
        (prevVoicedChord.chord.seventh is None)):
        if prevPrevVoicedChord.bass.absPitch < prevVoicedChord.bass.absPitch:
            direction = 'up'
        elif prevPrevVoicedChord.bass.absPitch == prevVoicedChord.bass.absPitch:
            direction = 'unison'
        else:
            direction = 'down'
        
        if ((direction == 'up') and (voicedChord.bass.absPitch - prevVoicedChord.bass.absPitch not in [1,2]) or
            (direction == 'unison') and (voicedChord.bass.absPitch - prevVoicedChord.bass.absPitch != 0) or
            (direction == 'down') and (voicedChord.bass.absPitch - prevVoicedChord.bass.absPitch not in [-1, -2])):
            isPassingOrPedal = False
        else: isPassingOrPedal = True
        
        if isPassingOrPedal == False and not prevVoicedChord.isI64():
            return False
        if ((isPassingOrPedal == False) and
              (voicedChord.relativeChord not in RelativeChords.fiveChords)):
            return False
        # else continue because it's a passing or pedal

    return True # passed all

def isLegal(voicedChord: VoicedChord, prevVoicedChord: VoicedChord, prevPrevVoicedChord: VoicedChord):
    if prevVoicedChord is None: # it's the first chord
        if singleChordLegalityChecks(voicedChord):
            return True

    elif prevPrevVoicedChord is None: # it's the second chord
        if (singleChordLegalityChecks(voicedChord) and
            dualChordLegalityChecks(voicedChord, prevVoicedChord)):
            # time2 = time()
            # print('single+dual', (time2 - time1)*1000)
            return True
        # time2 = time()
        # print('single+dual', (time2 - time1)*1000)
    
    else:
        if (singleChordLegalityChecks(voicedChord) and
            dualChordLegalityChecks(voicedChord, prevVoicedChord) and 
            triChordLegalityChecks(voicedChord, prevVoicedChord, prevPrevVoicedChord)):
            # time2 = time()
            # print('single+dual+tri', (time2 - time1)*1000)
            return True 
        # time2 = time()
        # print('single+dual+tri', (time2 - time1)*1000)
    return False

# take in the previous beat's VoicedChord, return list of RelativeChord objects
def getRelativeChordCandidates(prevVoicedChord: VoicedChord, initKeySig: KeySig): 
    if prevVoicedChord is None: # first chord --> only allow I chord in root position
        if initKeySig.mode == 'M': return [RelativeChord(1,'M',0)]
        else: return [RelativeChord(1,'m',0)]
    
    if (prevVoicedChord.relativeChord.scaleDegree == 2 and # if neapolitan chord, only allow 5 chords and cad64
        prevVoicedChord.relativeChord.accidental == -1):
        return RelativeChords.fiveChords + [RelativeChord(1,'M',2)]


    relativeChordCandidates: set[RelativeChord] = set()
    # grab chords for major keys
    if prevVoicedChord.keySig.mode == 'M':
        if prevVoicedChord.relativeChord in RelativeChords.majorTonic + RelativeChords.majorPredominant:
            relativeChordCandidates.update(RelativeChords.majorTonic)
            relativeChordCandidates.update(RelativeChords.majorTonicMixture)
            relativeChordCandidates.update(RelativeChords.majorPredominant)
            relativeChordCandidates.update(RelativeChords.majorPredominantMixture)
            relativeChordCandidates.update(RelativeChords.majorDominant)
            relativeChordCandidates.update(RelativeChords.majorDominantMixture)
        else: # prevVoicedChord.relativeChord in RelativeChords.majorDominant
            relativeChordCandidates.update(RelativeChords.majorTonic)
            relativeChordCandidates.update(RelativeChords.majorTonicMixture)
            relativeChordCandidates.update(RelativeChords.majorDominant)
            relativeChordCandidates.update(RelativeChords.majorDominantMixture)

        # don't allow 'original' chord to come after mixture
        if prevVoicedChord.relativeChord in RelativeChords.majorMixture: # if prevChord is mode mixture
                bannedScaleDegree = prevVoicedChord.relativeChord.scaleDegree
                for relativeChord in relativeChordCandidates:
                    if relativeChord.scaleDegree == bannedScaleDegree: 
                        relativeChordCandidates.remove(relativeChord)
        
        return list(copy.deepcopy(relativeChordCandidates)) # prevent aliasing of relativeChords when adding them to the voicedChord
    
    # grab from chords for minor keys
    if prevVoicedChord.keySig.mode == 'm':
        if prevVoicedChord.relativeChord in RelativeChords.minorTonic + RelativeChords.minorPredominant:
            relativeChordCandidates.update(RelativeChords.minorTonic)
            relativeChordCandidates.update(RelativeChords.minorTonicMixture)
            relativeChordCandidates.update(RelativeChords.minorPredominant)
            relativeChordCandidates.update(RelativeChords.minorPredominantMixture)
            relativeChordCandidates.update(RelativeChords.minorDominant)
        else: # prevChord in RelativeChords.minorDominant
            relativeChordCandidates.update(RelativeChords.minorTonic)
            relativeChordCandidates.update(RelativeChords.minorTonicMixture)
            relativeChordCandidates.update(RelativeChords.minorDominant)
        
        # don't allow 'original' chord to come after mixture
        if prevVoicedChord.relativeChord in RelativeChords.minorMixture: # if prevChord is mode mixture
                bannedScaleDegree = prevVoicedChord.relativeChord.scaleDegree
                for relativeChord in relativeChordCandidates:
                    if relativeChord.scaleDegree == bannedScaleDegree: 
                        relativeChordCandidates.remove(relativeChord)

        return list(relativeChordCandidates)

def solve(app, solveChordsOnly: bool):
    # if solveChordsOnly, get curr beat of first missing chord only
    currBeat = app.staff.getCurrBeat(solveChordsOnly) 

    if currBeat is None: # staff is full
        return app.staff.staff
    else:
        # get prevVoicedChord and prevPrevVoicedChord
        if currBeat == 0: 
            prevPrevVoicedChord, prevVoicedChord = None, None
        elif currBeat == 1: 
            prevPrevVoicedChord = None
            prevVoicedChord: VoicedChord = app.staff.staff[currBeat-1]
        else:
            prevPrevVoicedChord: VoicedChord = app.staff.staff[currBeat-2] 
            prevVoicedChord: VoicedChord = app.staff.staff[currBeat-1]

        # get local KeySig
        if prevVoicedChord is None:
            keySig = app.initKeySig
        else: keySig = prevVoicedChord.keySig

        # ADD keySig to the VoicedChord
        oldKeySig = app.staff.staff[currBeat].keySig
        app.staff.staff[currBeat].keySig = keySig
        app.staff.staff[currBeat].updateChord()

        # get list of RelativeChord object candidates
        if app.staff.staff[currBeat].relativeChord is None:
            relativeChordCandidates = getRelativeChordCandidates(prevVoicedChord, app.initKeySig)
        else: relativeChordCandidates = [app.staff.staff[currBeat].relativeChord] # use predefined chord
        # print(currBeat, relativeChordCandidates)
        shuffle(relativeChordCandidates)
        
        for relativeChordCandidate in relativeChordCandidates:
            # ADD relativeChord to the VoicedChord
            oldRelativeChord = app.staff.staff[currBeat].relativeChord
            app.staff.staff[currBeat].relativeChord = relativeChordCandidate
            app.staff.staff[currBeat].updateChord() 

            # make a list (voices) of notes in the current beat that aren't filled
            unfilledVoiceIndexes = []
            for note, voiceIndex in zip(app.staff.staff[currBeat].satbList, [0,1,2,3]):
                if note is None:
                    unfilledVoiceIndexes.append(voiceIndex)

            # convert RelativeChord to Chord for getSatbCandidates
            chordCandidate = relativeChordCandidate.relativeChordToChord(app.initKeySig)

            # get note candidates for the requested voices
            # eg. {0:[Note,Note,Note],2:[...],3:[...]}
            satbCandidatesDict = Staff.getSatbCandidates(chordCandidate, unfilledVoiceIndexes)

            for voiceIndex in satbCandidatesDict: # shuffle the list for each voiceIndex
                shuffle(satbCandidatesDict[voiceIndex])
            
            # voices that weren't requested (because they're already filled) get put into the dict
            filledVoiceIndexes = [voice for voice in [0,1,2,3] if voice not in unfilledVoiceIndexes]
            for voiceIndex in filledVoiceIndexes:
                if voiceIndex not in satbCandidatesDict:
                    satbCandidatesDict[voiceIndex] = [app.staff.staff[currBeat].satbList[voiceIndex]]

            # ADD s,a,t,b to VoicedChord
            for sCandidate in satbCandidatesDict[0]:
                oldSopCandidate = app.staff.staff[currBeat].soprano
                app.staff.staff[currBeat].soprano = sCandidate
                app.staff.staff[currBeat].updateSatbList()
                for aCandidate in satbCandidatesDict[1]:
                    oldAltoCandidate = app.staff.staff[currBeat].alto
                    app.staff.staff[currBeat].alto = aCandidate
                    app.staff.staff[currBeat].updateSatbList()
                    for tCandidate in satbCandidatesDict[2]:
                        oldTenorCandidate = app.staff.staff[currBeat].tenor
                        app.staff.staff[currBeat].tenor = tCandidate
                        app.staff.staff[currBeat].updateSatbList()
                        for bCandidate in satbCandidatesDict[3]:   
                            oldBassCandidate = app.staff.staff[currBeat].bass                         
                            app.staff.staff[currBeat].bass = bCandidate
                            app.staff.staff[currBeat].updateSatbList()
                            voicedChord: VoicedChord = app.staff.staff[currBeat]
                            if isLegal(voicedChord, prevVoicedChord, prevPrevVoicedChord):
                                solution = solve(app, solveChordsOnly)
                                if solution != None:
                                    return solution
                            app.staff.staff[currBeat].bass = oldBassCandidate
                            app.staff.staff[currBeat].updateSatbList()
                        app.staff.staff[currBeat].tenor = oldTenorCandidate
                        app.staff.staff[currBeat].updateSatbList()
                    app.staff.staff[currBeat].alto = oldAltoCandidate
                    app.staff.staff[currBeat].updateSatbList()
                app.staff.staff[currBeat].soprano = oldSopCandidate
                app.staff.staff[currBeat].updateSatbList()
                            
            app.staff.staff[currBeat].relativeChord = oldRelativeChord
            app.staff.staff[currBeat].updateChord()
        
        # all combinations failed
        app.staff.staff[currBeat].keySig = oldKeySig
        app.staff.staff[currBeat].updateChord()
        return None

def solveWrapper(app, solveChordsOnly=False):
    oldStaff = copy.deepcopy(app.staff)
    
    # recursively solve entire staff and backtrack if necessary
    if solve(app, solveChordsOnly) is None: # solve in place
        app.staff = oldStaff # undo if failed to solve
    
    if solveChordsOnly: # solving chords only just solves all then delete notes
        app.staff.clearNotes()

    app.staff.updateNotePositions(app)
    resetAddNoteCandidatePositions(app)
    
def loadImages(app):
    app.tclef = Image.open('images/tclef.png')
    app.tclefWidth, app.tclefHeight = app.tclef.width * 0.14, app.tclef.height * 0.14
    app.tclef = CMUImage(app.tclef)

    app.bclef = Image.open('images/bclef.png')
    app.bclefWidth, app.bclefHeight = app.bclef.width * 0.08, app.bclef.height * 0.08
    app.bclef = CMUImage(app.bclef)

    app.bracket = Image.open('images/bracket.png')
    app.bracketWidth, app.bracketHeight = app.bracket.width * 0.25, app.bracket.height * 0.3
    app.bracket = CMUImage(app.bracket)

    app.flat = Image.open('images/flat.png')
    app.flatWidth, app.flatHeight = app.flat.width * 0.1, app.flat.height * 0.1
    app.flat = CMUImage(app.flat)

    app.natural = Image.open('images/natural.png')
    app.naturalWidth, app.naturalHeight = app.natural.width * 0.13, app.natural.height * 0.13
    app.natural = CMUImage(app.natural)

    app.sharp = Image.open('images/sharp.png')
    app.sharpWidth, app.sharpHeight = app.sharp.width * 0.1, app.sharp.height * 0.1
    app.sharp = CMUImage(app.sharp)

def initButtons(app):
    app.arrowSelectorButtonList = [ArrowSelectorButton('keySigLetterButton',140,750,180,50,
                                                       ['C','D','E','F','G','A','B'], [None]),
                                   ArrowSelectorButton('keySigAcciButton',140,800,180,50,
                                                       [0,1,-1], ['Natural','Sharp','Flat']),
                                   ArrowSelectorButton('keySigModeButton',140,850,180,50,
                                                       ['major','minorHarmonic','minorMelodicAscending',
                                                        'dorian','phrygian','lydian','mixolydian','aeolian','locrian',
                                                        'majorPentatonic','minorPentatonic','wholeTone'],
                                                       ['Major','Minor','Minor(Asc.)','Dorian','Phrygian','Lydian','Mixolydian',
                                                        'Aeolian','Locrian','Major(Pen.)','Minor(Pen.)','Whole Tone']),
                                  ]
    
    app.confirmButtonList = [ConfirmButton('keySigConfirm',10,875,260,40,'Change Key Sig', 
                                           app.arrowSelectorButtonList[0:3]),
                             ConfirmButton('generateMusic', app.halfWidth-110, 700, 220, 70, 
                                           'Generate Music!', []),
                             ConfirmButton('generateChords', app.halfWidth-110, 775, 220, 40, 
                                           'Generate Chords Only', []),
                             ConfirmButton('clearAll', app.halfWidth-195, 840, 390, 55, 
                                           'Clear Everything', []),
                             ConfirmButton('clearNotes', app.halfWidth-195, 900, 190, 40, 
                                           'Clear Notes Only', []),
                             ConfirmButton('clearChords', app.halfWidth+5, 900, 190, 40, 
                                           'Clear Chord Labels', []),
                             ConfirmButton('exportMIDI', app.halfWidth+260, 900, 180, 40, 
                                           'Export MIDI', []),
                             ConfirmButton('generatorAllowedChords', app.halfWidth+220, 720, 200, 40, 
                                           'Allowed Chords', []),
                             ConfirmButton('generatorVoiceLeadingRules', app.halfWidth+220, 760, 200, 40, 
                                           'Voice Leading Rules', [])
                            ]
    
def initKeySig(app, letter, accidental, mode):
    app.staff.clearAll()
    app.initKeySig = KeySig(NoOctaveNote(letter, accidental), mode)
    
    app.firstBeatX = 160 + 15*abs(app.initKeySig.fifths)
    updateBeatXPositions(app) # new key sig changes beat X positions

# updates candidates (cx, cy, note) list for a beat index
def updateAddNoteCandidatePositions(app):
    if app.hoveringRegionY is None:
        return []
    
    match app.hoveringRegionY:
        case 'treble':
            voices = [0,1]
        case 'bass':
            voices = [2,3] 
        case _:
            return []
        
    notesFilled = 2 - app.staff.staff[app.hoveringBeat].satbList[voices[0]:voices[1]+1].count(None) # 0,1,2
    if notesFilled == 2:
        return []
    
    if notesFilled == 0:
        # get all notes from bottom of lower voice to top of upper voice
        if app.staff.staff[app.hoveringBeat].chord is None: # no chord -> get ALL notes in voice's range
            notes = app.initKeySig.getAllDiatonicNotesWithinRange(range(min(Ranges.rangeDict[voices[1]]), 
                                                                        max(Ranges.rangeDict[voices[0]])+1))
        else: # has chord -> get candidates for both voices
            satbCandidates: dict = Staff.getSatbCandidates(app.staff.staff[app.hoveringBeat].chord, voices, False)
            # set comprehension to flatten dict values to single list and remove duplicates
            notes = list({x for v in satbCandidates.values() for x in v})
    else: # 1 note filled
        # find which voice is unfilled and filled
        if voices == [0,1]:
            if app.staff.staff[app.hoveringBeat].soprano is None:
                unfilledVoice = 0
            else: unfilledVoice = 1
        if voices == [2,3]:
            if app.staff.staff[app.hoveringBeat].tenor is None:
                unfilledVoice = 2
            else: unfilledVoice = 3
        filledVoice = voices[0] if unfilledVoice == voices[1] else voices[1]
        # check if the voice's note is in the other voice's range
        if app.staff.staff[app.hoveringBeat].satbList[filledVoice].absPitch in Ranges.rangeDict[unfilledVoice]:
            # yes: get all candidates
            if app.staff.staff[app.hoveringBeat].chord is None:
                notes = app.initKeySig.getAllDiatonicNotesWithinRange(range(min(Ranges.rangeDict[voices[1]]), 
                                                                            max(Ranges.rangeDict[voices[0]])+1))
            else:
                satbCandidates: dict = Staff.getSatbCandidates(app.staff.staff[app.hoveringBeat].chord, voices, False)
                notes = list({x for v in satbCandidates.values() for x in v})
        else:
            # no: get other voice's candidates
            if app.staff.staff[app.hoveringBeat].chord is None:
                notes = app.initKeySig.getAllDiatonicNotesWithinRange(Ranges.rangeDict[unfilledVoice])
            else:
                notes = Staff.getSatbCandidates(app.staff.staff[app.hoveringBeat].chord, [unfilledVoice], False)[unfilledVoice]
    
    # get note positions
    result = []
    for note in notes:
        offsetY = note.getNoteOffsetY(app.staffLineSpacingHalf)
        cx = app.firstBeatX+(app.beatSpacingX*app.hoveringBeat)
        cy = app.trebleC4PosY+offsetY if app.hoveringRegionY == 'treble' else app.bassC4PosY+offsetY
        result.append((cx, cy, note))
    app.addNoteCandidatePositions[app.hoveringBeat] = result

def resetAddNoteCandidatePositions(app): # call every time ui updates or staff changes
    app.addNoteCandidatePositions = [[] for _ in range(app.staff.beats)]

def updateBeatXPositions(app):
    app.beatXList = [app.firstBeatX+(app.beatSpacingX*beat) for beat in range(app.staff.beats)]

def onAppStart(app):
    # final app attributes
    app.stepsPerSecond = 24
    app.halfWidth = app.width // 2
    
    # staff rendering constants
    app.beatSpacingX = 80
    app.trebleC4PosY = 324
    app.bassC4PosY = 444
    
    app.bracketY = 384
    app.bracketHalfWidth = 160
    app.lineWidth = 3
    app.beatLabelY = app.bracketY - 250
    app.chordLabelY = app.bracketY + 260
    app.labelSize = 26

    app.noteHeadWidth = 25
    app.stemHeight = 50
    app.staffLineSpacing = 20
    app.staffLineSpacingHalf = app.staffLineSpacing // 2

    app.windowMargin = 100 # pixels in all directions
    app.doubleWindowMargin = app.windowMargin*2

    # modified by scrolling
    app.bracketX = 20
    app.firstBeatX = 140
    app.scrolls = 0

    # load ui elements
    initButtons(app)
    loadImages(app)

    # init key sig and chord palette
    initKeySig(app, 'C', 0, 'major')
    app.chordPalette = KeySig.generateChordPalette()

    # init staff
    app.staff = Staff(8) # 8 beats
    
    # init mouse hover tracking variables
    app.hoveringRegionY = None # None, 'treble', 'bass', 'chordLabel'
    app.hoveringBeat = None
    
    # init add note candidate positions
    resetAddNoteCandidatePositions(app)

    # init active window
    app.activeWindow = None # home screen

    # framerate debug
    app.stepCounter = 0
    app.lastStepTime = time()

# -1: right 1: left
def scroll(app, pixels, direction):
    if (direction == -1) or ((direction == 1) and (app.scrolls != 0)):
        app.bracketX += pixels*direction
        app.firstBeatX += pixels*direction
        updateBeatXPositions(app)
        app.hoveringBeat = None
        resetAddNoteCandidatePositions(app)
        app.staff.offsetNotePositions(pixels, direction)
        app.scrolls += -direction

def drawStaffAndLabels(app):
    if -300 < app.bracketX: # draw only if on canvas
        # bracket and vertical line
        drawImage(app.bracket, app.bracketX, app.bracketY, width=app.bracketWidth, height=app.bracketHeight, align='center')
        drawLine(app.bracketX+20, app.bracketY-162, app.bracketX+20, app.bracketY+162, lineWidth=app.lineWidth)

        # clefs
        drawImage(app.tclef, app.bracketX+60, app.bracketY-117, width=app.tclefWidth, height=app.tclefHeight, align='center')
        drawImage(app.bclef, app.bracketX+60, app.bracketY+116, width=app.bclefWidth, height=app.bclefHeight, align='center')

        # keySigLabel
        drawLabel(str(app.initKeySig)+':', app.bracketX+60, app.chordLabelY, size=app.labelSize)

        # 'Beat:'
        drawLabel('Beat:', app.bracketX+60, app.beatLabelY, size=app.labelSize)

        # draw keySig Symbols
        if app.initKeySig.fifths < 0: # draw flats
            flats = abs(app.initKeySig.fifths)
            for flat in range(flats):
                cx = app.bracketX+95 + (flat*15)
                # treble clef
                cy = app.trebleC4PosY + KeySigSymbolsOffsets.tClefFlatOffsets[flat % 7]
                drawImage(app.flat, cx, cy, width=app.flatWidth, height=app.flatHeight, align='center')

                # bass clef
                cy = app.bassC4PosY + KeySigSymbolsOffsets.bClefFlatOffsets[flat % 7]
                drawImage(app.flat, cx, cy, width=app.flatWidth, height=app.flatHeight, align='center')
        
        if 0 < app.initKeySig.fifths: # draw sharps
            sharps = app.initKeySig.fifths
            for sharp in range(sharps):
                cx = app.bracketX+95 + (sharp*15)
                # treble clef
                cy = app.trebleC4PosY + KeySigSymbolsOffsets.tClefSharpOffsets[sharp % 7]
                drawImage(app.sharp, cx, cy, width=app.sharpWidth, height=app.sharpHeight, align='center')

                # bass clef
                cy = app.bassC4PosY + KeySigSymbolsOffsets.bClefSharpOffsets[sharp % 7]
                drawImage(app.sharp, cx, cy, width=app.sharpWidth, height=app.sharpHeight, align='center')

    # staff lines
    for i in range(5):
        # treble clef
        drawLine(app.bracketX+20, app.bracketY-app.bracketHalfWidth+(app.staffLineSpacing*i), 
                 app.width, app.bracketY-app.bracketHalfWidth+(app.staffLineSpacing*i), lineWidth=app.lineWidth)
        # bass clef
        drawLine(app.bracketX+20, app.bracketY+app.bracketHalfWidth-(app.staffLineSpacing*i), 
                 app.width, app.bracketY+app.bracketHalfWidth-(app.staffLineSpacing*i), lineWidth=app.lineWidth)

def drawChordAndBeatLabels(app):
    for beat in range(app.staff.beats):
        cx: int = app.beatXList[beat]
        cy = app.chordLabelY

        # skip if the cx is off the canvas
        if cx < -30: continue
        if app.width+30 < cx: break

        # draw beat no.
        drawLabel(str(beat+1), cx, app.beatLabelY, size=app.labelSize)

        # draw a grey hit box when hovering over beat
        if app.hoveringRegionY == 'chordLabel' and app.hoveringBeat == beat:
            drawRect(cx-25, cy-25, 65, 50, opacity=10)
        
        # draw chord
        relativeChord = app.staff.staff[beat].relativeChord
        if relativeChord is not None:
            numeral, inversion = relativeChord.numeral

            # draw numeral (omit half diminished if present)
            if numeral[-1] != 'ø':
                drawLabel(numeral, cx, cy, size=app.labelSize)
            else:
                drawLabel(numeral[:-1], cx, cy, size=app.labelSize)

            # calc inversion label location and draw it
            if 'V' in numeral or '#' in numeral:
                inversionOffsetX = (7*len(numeral))+(5*len(inversion)) # smart offset based on size of label
            else:
                inversionOffsetX = (5*len(numeral))+(5*len(inversion))
            drawLabel(inversion, cx+inversionOffsetX, cy+12, 
                      size=app.labelSize-8)
            
            # draw half diminished sign as superscript (if applicable)
            if numeral[-1] == 'ø':
                drawLabel('ø', cx+inversionOffsetX-8, cy-5, 
                          size=app.labelSize-10)

def drawNote(app, beat, voiceIndex, cx, cy):
    # note head
    drawOval(cx, cy, app.noteHeadWidth, app.staffLineSpacing) 
    
    if voiceIndex in [0,2]:
        # stems up
        drawLine(cx+(app.noteHeadWidth*0.45), cy,
                 cx+(app.noteHeadWidth*0.45), cy-app.stemHeight,
                 lineWidth=app.lineWidth)
    else:
        # stems down
        drawLine(cx-(app.noteHeadWidth*0.45), cy,
                 cx-(app.noteHeadWidth*0.45), cy+app.stemHeight,
                 lineWidth=app.lineWidth)
    
    # accidental
    note = app.staff.staff[beat].satbList[voiceIndex]
    noOctaveNote = NoOctaveNote(note.letter, note.accidental)
    if noOctaveNote not in app.initKeySig.scale:
        accidental = app.staff.staff[beat].satbList[voiceIndex].accidental
        if accidental == 0: # natural
            drawImage(app.natural, cx-28, cy, 
                        width=app.naturalWidth, height=app.naturalHeight, align='center')
        elif accidental < 0: # flat 
            for flat in range(abs(accidental)):
                drawImage(app.flat, cx-28-(12*flat), cy-9, 
                            width=app.flatWidth*1.2, height=app.flatHeight*1.2, align='center')
        elif 0 < accidental: # sharp
            for sharp in range(accidental):
                drawImage(app.sharp, cx-28-(17*sharp), cy, 
                            width=app.sharpWidth*1.2, height=app.sharpHeight*1.2, align='center')
    
    if voiceIndex in [0,1]:
        # leger lines above tclef
        for lineY in range(app.trebleC4PosY-120, cy-1, -app.staffLineSpacing):
            drawLine(cx-20, lineY, cx+20, lineY, lineWidth=app.lineWidth)
        # leger lines below tclef
        for lineY in range(app.trebleC4PosY, cy+1, app.staffLineSpacing):
            drawLine(cx-20, lineY, cx+20, lineY, lineWidth=app.lineWidth)
    else:
        # leger lines above bclef
        for lineY in range(app.bassC4PosY, cy-1, -app.staffLineSpacing):
            drawLine(cx-20, lineY, cx+20, lineY, lineWidth=app.lineWidth)
        # leger lines below bclef
        for lineY in range(app.bassC4PosY+120, cy+1, app.staffLineSpacing):
            drawLine(cx-20, lineY, cx+20, lineY, lineWidth=app.lineWidth)

def drawNotes(app):
    for beat in range(len(app.staff.staffNotePositions)):
        # get a cx value from the voices of the current beat
        # because all notes have the same cx for a given beat
        for voice in range(4):
            cx = app.staff.staffNotePositions[beat][voice][0]
            if cx != None: break
        
        # skip if the cx is off the canvas
        if isinstance(cx, int) and cx < -40: continue
        if isinstance(cx, int) and app.width+40 < cx: break

        # just the index 1 of each (cx, cy) tuple
        sopCY = app.staff.staffNotePositions[beat][0][1]
        altoCY = app.staff.staffNotePositions[beat][1][1]
        tenorCY = app.staff.staffNotePositions[beat][2][1]
        bassCY = app.staff.staffNotePositions[beat][3][1]
        
        if sopCY != None: drawNote(app, beat, 0, cx, sopCY)
        if altoCY != None: drawNote(app, beat, 1, cx, altoCY)
        if tenorCY != None: drawNote(app, beat, 2, cx, tenorCY)    
        if bassCY != None: drawNote(app, beat, 3, cx, bassCY)

def drawButtons(app):
    for button in app.arrowSelectorButtonList:
        button.drawButton()
    for button in app.confirmButtonList:
        button.drawButton()

def drawMiscText(app):
    drawLabel('4 Part Chorale Generator and Editor', app.halfWidth, 45, size=42)
    drawLabel('Generator Settings', app.halfWidth+320, 700, size=28)

def drawAddNoteCandidates(app):
    if app.hoveringBeat != None:
        for cx, cy, note in app.addNoteCandidatePositions[app.hoveringBeat]:
            drawOval(cx, cy, app.noteHeadWidth, app.staffLineSpacing, opacity=20)

def drawWindow(app):
    drawRect(0, 0, app.width, app.height, opacity=20)
    drawRect(100,100, app.width-200, app.height-200, fill='white')

def drawGeneratorAllowedChordsWindowContent(app):
    pass

def drawGeneratorVoiceLeadingRulesWindowContent(app):
    pass

def redrawAll(app):
    drawButtons(app)
    drawMiscText(app)
    drawStaffAndLabels(app)
    drawChordAndBeatLabels(app)
    drawNotes(app)
    drawAddNoteCandidates(app)
    if app.activeWindow is not None:
        drawWindow(app)
        if app.activeWindow == 'generatorAllowedChords':
            drawGeneratorAllowedChordsWindowContent(app)
        if app.activeWindow == 'generatorVoiceLeadingRules':
            drawGeneratorVoiceLeadingRulesWindowContent(app)



def pointInCircle(x, y, cx, cy, r):
    return (((cx - x)**2 + (cy - y)**2) ** 0.5) < r

# x and y are the point coords
def pointInRect(x, y, left, top, width, height):
    x0 = left
    y0 = top
    x1 = left + width
    y1 = top + height
    if (x0 <= x <= x1) and (y0 <= y <= y1):
        return True

def printFrameTimes(app):
    frameTime = time() - app.lastStepTime
    app.stepCounter += 1
    print(frameTime)
    app.lastStepTime = time()

def onStep(app):
    # printFrameTimes(app)
    pass

def onHomeScreenMousePress(app, mouseX, mouseY):
    # only do note intersect checks if hovering over note areas
    if (app.hoveringRegionY in ['treble','bass']) and (app.hoveringBeat is not None):
        beat = app.hoveringBeat
        # intersect note heads
        for voice in range(4):
            if app.staff.staffNotePositions[beat][voice][0] != None:
                cx = app.staff.staffNotePositions[beat][voice][0]
                cy = app.staff.staffNotePositions[beat][voice][1]
                r = app.staffLineSpacingHalf + 3 # inflate hit box slightly
                if pointInCircle(mouseX, mouseY, cx, cy, r):
                    # remove note
                    app.staff.removeNote(beat, voice)
                    updateAddNoteCandidatePositions(app)
                    return
        
        # intersect addNoteCandidate heads
        r = app.staffLineSpacingHalf
        for cx, cy, note in app.addNoteCandidatePositions[beat]:
            if pointInCircle(mouseX, mouseY, cx, cy, r):
                app.staff.addNote(beat, note, app)
                app.addNoteCandidatePositions[beat] = []
                return
    
    # only do chord label intersect checks if hovering over chord label areas
    if (app.hoveringRegionY == 'chordLabel') and (app.hoveringBeat is not None):
        beat = app.hoveringBeat
        # intersect key sig label

        # intersect chord labels
        if app.hoveringBeat == beat:
            app.staff.staff[beat].relativeChord = None
            app.staff.staff[beat].updateChord()
        
    # intersect arrow selector buttons
    for button in app.arrowSelectorButtonList:
        if pointInRect(mouseX, mouseY, button.incrementButtonCX-(button.sideButtonHalfWidth), button.cy-(button.halfHeight), 
                    button.sideButtonWidth, button.height):
            # increase arrow
            button.increment()
            return
        elif pointInRect(mouseX, mouseY, button.decrementButtonCX-(button.sideButtonHalfWidth), button.cy-(button.halfHeight), 
                        button.sideButtonWidth, button.height):
            # decrease arrow
            button.decrement()
            return
    
    # intersect confirm buttons
    for button in app.confirmButtonList:
        if pointInRect(mouseX, mouseY, button.left, button.top, button.width, button.height):
            match button.name:
                case 'keySigConfirm':
                    # change key sig and clear staff
                    letter, accidental, mode = button.clickButton()
                    initKeySig(app, letter, accidental, mode)
                case 'generateMusic':
                    solveWrapper(app)
                case 'generateChords':
                    solveWrapper(app, True) # arg to generate chords only
                case 'clearAll':
                    app.staff.clearAll()
                    resetAddNoteCandidatePositions(app)
                case 'clearNotes':
                    app.staff.clearNotes()
                case 'clearChords':
                    app.staff.clearChords()
                    resetAddNoteCandidatePositions(app)
                case 'exportMIDI':
                    exportMIDI(app.staff.staff)
                case 'generatorAllowedChords':
                    app.activeWindow = 'generatorAllowedChords'
                case _:
                    print("button pressed but there's no onMousePress case for it :(")
            return

def onGeneratorAllowedChordsMousePress(app, mouseX, mouseY):
    # clicked outside window
    if not pointInRect(mouseX, mouseY, app.windowMargin, app.windowMargin, 
                       app.width-app.doubleWindowMargin, app.height-app.doubleWindowMargin):
        app.activeWindow = None

def onGeneratorVoiceLeadingRulesMousePress(app, mouseX, mouseY):
    # clicked outside window
    if not pointInRect(mouseX, mouseY, app.windowMargin, app.windowMargin, 
                       app.width-app.doubleWindowMargin, app.height-app.doubleWindowMargin):
        app.activeWindow = None

def onMousePress(app, mouseX, mouseY):
    match app.activeWindow:
        case None:
            onHomeScreenMousePress(app, mouseX, mouseY)
        case 'generatorAllowedChords':
            onGeneratorAllowedChordsMousePress(app,mouseX,mouseY)
        case 'generatorVoiceLeadingRules':
            onGeneratorVoiceLeadingRulesMousePress(app,mouseX,mouseY)

def updateHoveringRegionY(app, mouseY):
    oldHoveringRegionY = app.hoveringRegionY
    if 150 <= mouseY <= app.bracketY: # treble clef
        app.hoveringRegionY = 'treble'
    elif app.bracketY < mouseY <= 600: # bass clef
        app.hoveringRegionY = 'bass'
    elif 612 < mouseY <= app.chordLabelY+25:
        app.hoveringRegionY = 'chordLabel'
    else: 
        app.hoveringRegionY = None
    
    if oldHoveringRegionY != app.hoveringRegionY:
        print(app.hoveringRegionY)
        resetAddNoteCandidatePositions(app)

def onMouseMove(app, mouseX, mouseY):
    app.mouseX, app.mouseY = mouseX, mouseY
    # update hovering beat
    app.hoveringBeat = None
    for beat in range(len(app.beatXList)):
        if app.beatXList[beat]-25 < mouseX < app.beatXList[beat]+40:
            app.hoveringBeat = beat
            break
    
    updateHoveringRegionY(app, mouseY) # resets addNoteCandidates if changed
    
    # add note candidates for the current hovering beat
    if (app.hoveringBeat is not None) and (app.addNoteCandidatePositions[app.hoveringBeat] == []):
        updateAddNoteCandidatePositions(app)

def onKeyHold(app, keys):
    if 'right' in keys:
        scroll(app, 80, -1)
    if 'left' in keys:
        scroll(app, 80, 1)
    
def onKeyPress(app, key):
    if key in ['=', '+']:
        app.staff.addBeat()
        app.addNoteCandidatePositions.append([])
        updateBeatXPositions(app)

    elif key == '-':
        app.staff.removeBeat()
        app.addNoteCandidatePositions.pop()
        app.hoveringBeat = None # prevent addNoteCandidatePositions index out of range error
        updateBeatXPositions(app)

def exportMIDI(staff: list):
    # turn staff into 2d list of absPitches
    absPitchesStaff = []
    for beat in range(len(staff)):
        absPitchesStaff.append([None] * 4) # append list of 4 nones to the list (making it 2D)
        for voiceIndex in range(4):
            if staff[beat].satbList[voiceIndex] != None:
                absPitchesStaff[beat][voiceIndex] = staff[beat].satbList[voiceIndex].absPitch

    # create your MIDI object
    midi = MIDIFile(2) # 2 tracks

    channel = 0

    noteDuration = 1   # In beats
    noteVelocity = 100 # 0-127, 127 being full volume

    # init tempo, time sig, key sig to track 0
    startTrack = 0
    startTime = 0

    # # key sig (not working)
    # numberOfAccidentals = 4 # FCGD
    # accidentalType = SHARPS
    # mode = MAJOR

    # time sig 
    timeSignatureTop = 4
    timeSignatureBottom = 2
    clocksPerTick = 24 # definition for one per quarter note

    midi.addTempo(startTrack, startTime, 60)
    # midi.addKeySignature(startTrack, startTime, numberOfAccidentals, accidentalType, mode)
    # midi.addKeySignature(startTrack+1, startTime, numberOfAccidentals, accidentalType, mode)
    midi.addTimeSignature(startTrack, startTime, timeSignatureTop, timeSignatureBottom, clocksPerTick)


    # write midi notes
    for beat in range(len(absPitchesStaff)):
        currentVoice = 0
        for track in [0,1]: # sop+alto, tenor+bass
            # top voice
            pitch = absPitchesStaff[beat][currentVoice]
            if pitch != None:
                midi.addNote(track, channel, pitch, beat, noteDuration, noteVelocity)
            currentVoice += 1
            
            # bottom voice
            pitch = absPitchesStaff[beat][currentVoice]
            if pitch != None:
                midi.addNote(track, channel, pitch, beat, noteDuration, noteVelocity)
            currentVoice += 1

    # write to file
    currentUserDateTime = datetime.now()
    filename = f'chorale-{currentUserDateTime}.mid'

    with open(filename, 'wb') as outputFile:
        midi.writeFile(outputFile)
        print(f'wrote midi file to {filename}')

def main():
    # test()
    runApp(width=960, height=960)

if __name__ == '__main__':
    main()