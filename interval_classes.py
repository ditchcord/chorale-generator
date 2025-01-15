class Interval: # DO NOT MUTATE Interval objects
    # intervals with size 2,3,6,7 can be Mm: major minor
    # intervals with size 0,4,5,8 can be P: perfect
    # all intervals can be diminished or augmented
    MmSizes = {2,3,6,7} 
    PSizes = {1,4,5,8} 

    # no. of semitones for a Major x (size 2,3,6,7) or Perfect x (size 0,4,5,8)
    defaultSteps = {1:0,2:2,3:4,4:5,5:7,6:9,7:11,8:12}
    
    # modifiers are how many extra semitones to change after the defaultSteps
    MmTypeModifiers = {'d':-2,'m':-1,'M':0,'A':1}
    PTypeModifiers = {'d':-1,'P':0,'A':1}

    def __init__(self, interval: str):    
        # -- basic attributes (2)
        self.type = interval[0] # major minor diminished perfect augmented
        self.size = int(interval[1]) # 1,2,3,4,5,6,7,8
        
        if ((self.size in Interval.PSizes and self.type not in {'d','P','A'}) or
            (self.size in Interval.MmSizes and self.type not in {'d','m','M','A'})):
            raise TypeError('invalid interval')

        # -- calculated attributes (2)
        # self.steps - interval in semitones
        if self.size in Interval.MmSizes:
            self.steps =  Interval.defaultSteps[self.size] + Interval.MmTypeModifiers[self.type]
        else: # in PSizes
            self.steps = Interval.defaultSteps[self.size] + Interval.PTypeModifiers[self.type]
        
        # self.letterSteps - no. of letters to move up {1:0,2:1,3:2,4:3,5:4,6:5,7:6,8:7}
        if self.size == 0:
            self.letterSteps = 0
        else:
            self.letterSteps = self.size - 1

    def __str__(self): # 'm3'
        return f'{self.type}{self.size}'

    def __repr__(self): # "Interval('m3')"
        return f"Interval('{self.type}{self.size}')"

# for caching
class Intervals:
    P1 = Interval('P1') # 0 semitones
    
    m2 = Interval('m2') # 1 semitones
    
    M2 = Interval('M2') # 2 semitones
    
    m3 = Interval('m3') # 3 semitones
    
    M3 = Interval('M3') # 4 semitones
    
    P4 = Interval('P4') # 5 semitones
    
    A4 = Interval('A4') # 6 semitones
    d5 = Interval('d5')
    
    P5 = Interval('P5') # 7 semitones
    
    A5 = Interval('A5') # 8 semitones
    m6 = Interval('m6')
    
    M6 = Interval('M6') # 9 semitones
    d7 = Interval('d7')
    
    A6 = Interval('A6')
    m7 = Interval('m7') # 10 semitones
    
    M7 = Interval('M7') # 11 semitones
    
    P8 = Interval('P8') # 12 semitones
    





