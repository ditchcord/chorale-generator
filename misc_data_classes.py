class ChordStyles:
    triads = {'M', 'm','dim'} # major, minor, diminished
    sevenths = {'Mm7','m7','m7b5','dim7'} # dominant, minor, half dim, full dim

    # membership checking for setting numeral case (eg. iii or III)
    majorChords = {'M','Mm7'}
    minorChords = {'m','dim','m7','m7b5','dim7'}

    # diminished chords (for dim chord legality checks)
    dimChords = {'dim','m7b5','dim7'}

class Numerals:
    # LUTs for converting relativeChord to numeral for printing the chord analysis
    numeralsLUT = {1:'I',2:'II',3:'III',4:'IV',5:'V',6:'VI',7:'VII'}
    triadInversionsLUT = {0:'',1:'6',2:'64'}
    seventhInversionsLUT = {0:'7',1:'65',2:'43',3:'2'}

# class Triads:
#     intervalLUT = {'M': {3:M3, 5:P5},
#                    'm': {3:m3, 5:P5},
#                    'dim': {3:m3, 5:d5},
#                    'Mm7': {3:M3, 5:P5, 7:m7},
#                    'm7': {3:m3, 5:P5, 7:m7},
#                    'm7b5': {3:m3, 5:d5, 7:m7},
#                    'dim7': {3:m3, 5:d5, 7:d7}} 