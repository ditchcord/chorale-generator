from cmu_graphics import *

# button with plus and minus arrows to seek options. 
# Requires linkage to a ConfirmButton to activate
class ArrowSelectorButton:
    # put [None] in varDisplayList to display variableList directly
    def __init__(self, name: str, cx: int, cy: int, width: int, height: int, variableList: list, varDisplayList: list):
        # immutable attributes
        self.name = name
        self.cx = cx
        self.cy = cy
        self.width = width
        self.height = height
        self.halfWidth = self.width // 2
        self.halfHeight = self.height // 2
        self.variableList = variableList
        
        self.sideButtonWidth = 40
        self.sideButtonHalfWidth = self.sideButtonWidth // 2

        self.decrementButtonCX = self.cx-(self.halfWidth)-(self.sideButtonHalfWidth)
        self.incrementButtonCX = self.cx+(self.halfWidth)+(self.sideButtonHalfWidth)
        
        # self.varDisplayList
        if varDisplayList == [None]: self.varDisplayList = self.variableList
        else: self.varDisplayList = varDisplayList
        
        # mutable attributes DO NOT CHANGE DIRECTLY
        self.currVariableIndex = 0
        self.currVariable = self.variableList[self.currVariableIndex]

    def drawButton(self):
        drawRect(self.cx, self.cy, self.width, self.height, 
                 fill=None, border='black',borderWidth=3,align='center')
        # draw current variable
        drawLabel(self.varDisplayList[self.currVariableIndex], self.cx, self.cy, size=32)
        
        #decrement button
        drawRect(self.decrementButtonCX, self.cy, 40, self.height,
                 fill=None, border='black',borderWidth=3,align='center')
        drawLabel('-', self.decrementButtonCX, self.cy, size=32)

        #increment button
        drawRect(self.incrementButtonCX, self.cy, 40, self.height,
                 fill=None, border='black',borderWidth=3,align='center')
        drawLabel('+', self.incrementButtonCX, self.cy, size=32)

    def increment(self):
        self.currVariableIndex = (self.currVariableIndex+1) % len(self.variableList)
        self.currVariable = self.variableList[self.currVariableIndex]
    
    def decrement(self):
        self.currVariableIndex = (self.currVariableIndex-1) % len(self.variableList)
        self.currVariable = self.variableList[self.currVariableIndex]

# same as ArrowSelectorButton but returns the currVariable so that 
# action is made every time plus or minus is pressed
class ConfirmingArrowSelectorButton(ArrowSelectorButton):
    def increment(self):
        self.currVariableIndex = (self.currVariableIndex+1) % len(self.variableList)
        self.currVariable = self.variableList[self.currVariableIndex]
        return self.currVariable
    
    def decrement(self):
        self.currVariableIndex = (self.currVariableIndex-1) % len(self.variableList)
        self.currVariable = self.variableList[self.currVariableIndex]
        return self.currVariable

# put ArrowSelectorButton aliases into buttonList so that their current variables are returned when clickButton()
# or keep buttonList empty and program other behavior in onMousePress
class ConfirmButton:
    def __init__(self, name: str, left: int, top: int, width: int, height: int, label: str,
                 buttonList: list):
        self.name = name
        self.left = left
        self.top = top
        self.width = width
        self.height = height
        self.halfWidth = self.width // 2
        self.halfHeight = self.height // 2
        self.label = label
        self.buttonList = buttonList

    def drawButton(self):
        drawRect(self.left, self.top, self.width, self.height,
                 fill=None, border='black',borderWidth=3)
        drawLabel(self.label, self.left+(self.halfWidth), self.top+(self.halfHeight), size=20)
    
    # on button click, return variableList
    def clickButton(self):
        variableList = [button.currVariable for button in self.buttonList]
        return variableList

class ToggleButton:
    def __init__(self, label: str, left: int, top: int, width: int, height: int, variable, isToggled: bool):
        self.label = label
        self.left = left
        self.top = top
        self.width = width
        self.height = height
        self.halfWidth = self.width // 2
        self.halfHeight = self.height // 2
        self.variable = variable
        self.isToggled = isToggled

    def drawButton(self):
        if not self.isToggled:
            border = 'grey'
            borderWidth = '2'
        else:
            border = 'green'
            borderWidth = '3'
        drawRect(self.left, self.top, self.width, self.height,
                 fill=None, border=border,borderWidth=borderWidth)
        drawLabel(self.label, self.left+(self.halfWidth), self.top+(self.halfHeight), size=20)
    
    def clickButton(self):
        self.isToggled = not self.isToggled

class KeySigSymbolsOffsets:
    tClefFlatOffsets = [-68,-98,-58,-88,-48,-78,-38]
    bClefFlatOffsets = [72,42,82,52,92,62,102]
    tClefSharpOffsets = [-100,-70,-110,-80,-50,-90,-60]
    bClefSharpOffsets = [40,70,30,60,90,50,80]

def test():
    pass

if __name__ == '__main__':
    test()