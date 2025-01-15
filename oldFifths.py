# (2) self.fifths - number of sharps/flats to be rendered in the key sig (negative is flat)
    # accidental type that appears most in scale will be the chosen one
    # only accidentals up to the first gap in circle of fifths will be added
    # eg. FCGDE --> FCGD (because A is missing)
    # flats: list[str] = []
    # sharps: list[str] = []
    # for note in self.scale:
    #     if 0 < note.accidental:
    #         sharps.extend([note.letter for _ in range(note.accidental)])
    #     elif note.accidental < 0:
    #         flats.extend([note.letter for _ in range(note.accidental)])

    # print(flats)
    # print(sharps)
    # orderedFlats: list[str] = []
    # doubleBreak = False
    # while 0 < len(flats):
    #     for fifth in KeySig.orderOfFlats: # [B,E,A,D,G,C,F]
    #         if fifth in flats:
    #             flats.remove(fifth)
    #             orderedFlats.append(fifth)
    #         else: 
    #             doubleBreak = True
    #             break
    #     if doubleBreak: break

    # orderedSharps: list[str] = []
    # doubleBreak = False
    # while 0 < len(sharps):
    #     for fifth in KeySig.orderOfSharps: # [F,C,G,D,A,E,B]
    #         if fifth in sharps:
    #             sharps.remove(fifth)
    #             orderedSharps.append(fifth)
    #         else:
    #             doubleBreak = True
    #             break
    #     if doubleBreak: break

    # print(orderedFlats)    
    # print(orderedSharps) 
    # if len(orderedSharps) < len(orderedFlats):
    #     self.fifths = -1 * len(orderedFlats)
    # else:
    #     self.fifths = len(orderedSharps)
    # print(self.scale, self.fifths)