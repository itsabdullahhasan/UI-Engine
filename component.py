import pygame

class Container:
    def __init__(self, parent, position, dimensions, background, enabled, id=None):
        self.visible = True
        self.parent = parent
        self.position = position
        self.dimensions = dimensions
        self.background = background    # ( "Mode" -> PNG/Colour, Imge/colour)
        self.children = []
        self.enabled = enabled
        self.id = id
        self.hover = False
        self.arrange = None        
        self.spacing = 0
        self.padding = (0,0)

    def addChild(self, position, dimensions, background,id=None):
        child = Container(self, position, dimensions, background, self.enabled,id)
        self.children.append(child)
        self.arrangeChildren()
        return child
    
    def removeSelf(self):
        if self.parent is None:
            return

        self.parent.children.remove(self)
        self.parent = None  
    def isEnabled(self):
        if not self.enabled:
            return False
        if self.parent:
            return self.parent.isEnabled()
        return True

    def isVisible(self):
        if not self.visible:
            return False
        if self.parent:
            return self.parent.isVisible()
        return True

    def setEnabled(self, state):
        self.enabled = state

    def setVisible(self, state):
        self.visible = state

    def getAbsolutePos(self):
        if self.parent == None:
            return self.position
        else:
            p1 = self.parent.getAbsolutePos()
            return (self.position[0] + p1[0], self.position[1] + p1[1])

    def getObject(self,id):
        obj = None
        if self.id == id:
            obj = self
        else:
            for i in self.children:
                obj = i.getObject(id)
                if not(obj is None):
                    break
        return obj
    
    def getChild(self,id):
        for i in self.children:
            if i.id == id:
                return i
        return None

    def mouseCheck(self,mousePos):
        xy = self.getAbsolutePos()
        if mousePos[0] > xy[0] and mousePos[0] < (xy[0] + self.dimensions[0]):
            if mousePos[1] > xy[1] and mousePos[1] < (xy[1] + self.dimensions[1]):
                return True
        
        return False

    def mouseOver(self, mousePos):
        if not self.isVisible() or not self.isEnabled():
            return None

        if not self.mouseCheck(mousePos):
            return None

        for i in reversed(self.children):
            obj = i.mouseOver(mousePos)
            if obj is not None:
                return obj

        return self

    def onHover(self):
        pass

    def onMouseDown(self):
        pass

    def onMouseUp(self):
        pass

    def onClick(self):
        pass

    def update(self):
        for child in self.children:
            child.update()

    def centre(self, direction):
        direction = direction.lower()
        if self.parent is None:
            pass
        else:
            if direction == "x" or direction == "horizontal":
                length = self.dimensions[0]
                length = length // 2
                plength = self.parent.dimensions[0]
                plength = plength // 2
                newx = plength - length
                newy = self.position[1]

                self.position = (newx,newy)
            elif direction == "y" or direction == "vertical":
                length = self.dimensions[1]
                length = length // 2
                plength = self.parent.dimensions[1]
                plength = plength // 2
                newx = self.position[0]
                newy = plength - length

                self.position = (newx,newy)

    def arrangeChildren(self):
        if self.arrange == "horizontal":
            currentx = 0 + self.padding[0]
            for i in range(len(self.children)):
                width = self.children[i].dimensions[0]
                self.children[i].position = (currentx,self.children[i].position[1])
                currentx += width + self.spacing
        elif self.arrange == "vertical":
            currenty = 0 + self.padding[1]
            for i in range(len(self.children)):
                height = self.children[i].dimensions[1]
                self.children[i].position = (self.children[i].position[0],currenty)
                currenty += height + self.spacing

    def renderSelf(self, surface):
        if self.background is not None:
            if self.background[0] == "Colour":
                pos = self.getAbsolutePos()

                pygame.draw.rect(
                    surface,
                    self.background[1],
                    (*pos, *self.dimensions)
                )



class Renderer:
    def __init__(self, surface):
        self.surface = surface

    def drawContainer(self, container):
        if not container.isVisible():
            return

        container.renderSelf(self.surface)

        for child in container.children:
            self.drawContainer(child)
class Ui:   
    def __init__(self,screen,screenSize):
        self.rootContainer = Container(None,(0,0),(screenSize[0],screenSize[1]),("Colour",(255,255,255)), True,"root")
        self.screen = screen
        self.hovered = None
        self.mouseDown = None
        self.mouseUp = None
        self.clicked = None
        self.renderer = Renderer(screen)
    def draw(self):
        self.renderer.drawContainer(self.rootContainer)
        if not(self.hovered is None):
            self.hovered.hover = False
    def getObject(self,id):
        return self.rootContainer.getObject(id)
    def getMouseObject(self):
        mousePos = pygame.mouse.get_pos()
        obj = self.rootContainer.mouseOver(mousePos)
        if not(obj is None):
            if obj.id == "root":
                obj = None
        return obj
    def events(self, events):
        self.hovered = self.getMouseObject()

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.mouseDown = self.getMouseObject()

                if self.mouseDown is not None:
                    self.mouseDown.onMouseDown()

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                releasedObject = self.getMouseObject()

                if self.mouseDown is not None:
                    self.mouseDown.onMouseUp()

                    if releasedObject is self.mouseDown:
                        self.mouseDown.onClick()

                self.mouseDown = None
                
    def addWindow(self, position, dimensions, background,label, id=None):
        child = Window(
            self.rootContainer,
            position,
            dimensions,
            background,
            self.rootContainer.enabled,
            label,
            id
        )
        self.rootContainer.children.append(child)
    def update(self):
        if self.hovered is not None:
            self.hovered.onHover()

        self.rootContainer.update()

        if self.hovered is not None:
            self.hovered.hover = False
class Window(Container):
    def __init__(self, parent, position, dimensions, background, enabled,label,id=None):
        super().__init__(parent,position,dimensions,background,enabled,label,id)
        #Minimum window dimensions is 40 height and 110 Width
        topbar = TopBar(self,(0,0),(self.dimensions[0],30),("Colour",(200,200,200)),self.enabled,"topbar")
        self.children.append(topbar)
        mainContainer = Container(self,(0,30),(self.dimensions[0],self.dimensions[1]-30),self.background,self.enabled,"maincontainer")
        self.children.append(mainContainer)

class Button(Container):
    def __init__(self, parent, position, dimensions, background, enabled, id=None):
        super().__init__(parent,position,dimensions,background,enabled,id)
        self.hover = False
        self.hoverColour = ("Colour",(200,0,0))
        self.baseColour = background
    def onHover(self):
        self.hover = True
    def update(self):
        if self.hover:
            self.background = self.hoverColour
        else:
            self.background = self.baseColour
        super().update()

class Label(Container):
    def __init__(self, parent, position, dimensions, text, colour, size, alignment, visible, enabled, id=None):
        font = pygame.font.Font(None, size)
        self.textSurface = font.render(text, True, colour)
        super().__init__(
            parent,
            position,
            dimensions,
            None,
            enabled,
            id
        )
        self.text = text
        self.colour = colour
        self.alignment = alignment
        self.visible = visible
        self.size = self.textSurface.get_size()

    def renderSelf(self, surface):
        pos = self.position
        if self.alignment[0] is None:
            pass
        elif self.alignment[0] == "left":
            pass
        elif self.alignment[0] == "right":
            newpos = pos[0] - self.size[0]
            pos = (newpos,pos[1])
        elif self.alignment[0] == "centre":
            newpos = (pos[0] - self.size[0]) // 2
            newpos = abs(newpos)
            pos = (newpos,pos[1])
        if self.alignment[1] is None:
            pass
        elif self.alignment[1] == "up":
            pass
        elif self.alignment[1] == "bottom":
            newpos = pos[1] - self.size[1]
            pos = (pos[0],newpos)
        elif self.alignment[1] == "middle":
            newpos = (pos[1] - self.size[1]) // 2
            newpos = abs(newpos)
            pos = (pos[0],newpos)

        pos = (self.getAbsolutePos()[0] - self.position[0] + pos[0], self.getAbsolutePos()[1] - self.position[1] + pos[1])
        surface.blit(self.textSurface, pos)
    def mouseOver(self, mousePos):
        if not self.isVisible() or not self.isEnabled():
            return None

        if not self.mouseCheck(mousePos):
            return None

        for i in reversed(self.children):
            obj = i.mouseOver(mousePos)
            if obj is not None:
                return obj

        return self.parent

class TopBar(Container):
    def __init__(self, parent, position, dimensions, background, enabled, label, id=None):
        super().__init__(parent,position,dimensions,background,enabled,id)
        self.dragging = False
        self.dragOffset = (0, 0)
        button = Button(self,(self.dimensions[0]-30,0),(30,30),("Colour",(150,150,150)),self.enabled)
        button.onClick = lambda: closeWindow(button)
        self.children.append(button)
        label2 = Label(self,(0,0),(self.dimensions[0]-30,30), label, (0,0,0), 28, ("left","middle"), self.visible,self.enabled, "label")
        self.children.append(label2)

    def onMouseDown(self):
        mousePos = pygame.mouse.get_pos()
        windowPos = self.parent.getAbsolutePos()

        self.dragOffset = (
            mousePos[0] - windowPos[0],
            mousePos[1] - windowPos[1]
        )
    
        self.dragging = True

    def update(self):
        if self.dragging:
            mousePos = pygame.mouse.get_pos()

            self.parent.position = (
                mousePos[0] - self.dragOffset[0],
                mousePos[1] - self.dragOffset[1]
            )

        super().update()

    def onMouseUp(self):
        self.dragging = False
    def onClick(self):
        self.dragging = False   

def closeWindow(button):
    window = button.parent.parent
    window.setVisible(False)
def openWindow(window):
    window.setVisible(True)

pygame.init()
screen = pygame.display.set_mode((1200,600))
ui = Ui(screen, (1200,600))

ui.addWindow((0,0),(400,200),("Colour",(100,100,100)),"main.py")


running = True
clock = pygame.time.Clock()
# Main Game Loop
while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    ui.events(events)
    ui.update()
    
    screen.fill("Black")
    ui.draw()
    pygame.display.flip()
    clock.tick(60)