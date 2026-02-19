import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import random, math

# ---------- Texture Loader ----------
def load_texture(file):
    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    img = pygame.image.load(file)
    img = pygame.transform.flip(img, False, True)
    data = pygame.image.tostring(img, "RGB", True)
    w, h = img.get_rect().size
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, w, h, 0, GL_RGB, GL_UNSIGNED_BYTE, data)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    return tex

def sphere(r, tex):
    quad = gluNewQuadric()
    gluQuadricTexture(quad, GL_TRUE)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    gluSphere(quad, r, 40, 40)
    glDisable(GL_TEXTURE_2D)

def orbit(r):
    glBegin(GL_LINE_LOOP)
    for i in range(100):
        a = 2*math.pi*i/100
        glVertex3f(r*math.cos(a),0,r*math.sin(a))
    glEnd()

# ---------- Setup ----------
pygame.init()
display = (1000,700)
pygame.display.set_mode(display, DOUBLEBUF|OPENGL)
gluPerspective(45, display[0]/display[1], 0.1, 200)
glEnable(GL_DEPTH_TEST)

# Lighting
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glLightfv(GL_LIGHT0, GL_POSITION, [0,0,0,1])

# Stars
stars = [(random.uniform(-80,80),
          random.uniform(-80,80),
          random.uniform(-80,80)) for _ in range(400)]

def draw_stars():
    glDisable(GL_LIGHTING)
    glBegin(GL_POINTS)
    for s in stars:
        glVertex3f(*s)
    glEnd()
    glEnable(GL_LIGHTING)

# Load textures
textures = {name: load_texture(name+".jpg") for name in
            ["sun","mercury","venus","earth","moon",
             "mars","jupiter","saturn","uranus","neptune"]}

# Planet data
planets = [
    ("mercury",4,0.3,1.5),
    ("venus",6,0.5,1.2),
    ("earth",8,0.6,1),
    ("mars",10,0.5,0.8),
    ("jupiter",14,1.2,0.5),
    ("saturn",18,1,0.4),
    ("uranus",22,0.8,0.3),
    ("neptune",26,0.8,0.2)
]

angles = {p[0]:0 for p in planets}
moon_angle = 0
cam_rot = 0
zoom = -40
speed = 1
clock = pygame.time.Clock()

# ---------- Main Loop ----------
running = True
while running:
    clock.tick(60)
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)

    for e in pygame.event.get():
        if e.type == QUIT:
            running=False

    keys = pygame.key.get_pressed()
    if keys[K_LEFT]: cam_rot += 1
    if keys[K_RIGHT]: cam_rot -= 1
    if keys[K_UP]: zoom += 1
    if keys[K_DOWN]: zoom -= 1
    if keys[K_1]: speed = 0.5
    if keys[K_2]: speed = 2

    glLoadIdentity()
    gluPerspective(45, display[0]/display[1], 0.1, 200)
    glTranslatef(0,-3,zoom)
    glRotatef(cam_rot,0,1,0)

    draw_stars()

    # Sun
    sphere(2, textures["sun"])

    # Planets
    for name,dist,size,spd in planets:
        orbit(dist)
        glPushMatrix()
        glRotatef(angles[name],0,1,0)
        glTranslatef(dist,0,0)
        glRotatef(angles[name]*2,0,1,0)
        sphere(size, textures[name])

        # Moon (only for Earth)
        if name=="earth":
            glPushMatrix()
            glRotatef(moon_angle,0,1,0)
            glTranslatef(1.5,0,0)
            sphere(0.2, textures["moon"])
            glPopMatrix()

        # Saturn Ring
        if name=="saturn":
            glDisable(GL_LIGHTING)
            glColor3f(0.8,0.8,0.5)
            quad = gluNewQuadric()
            gluDisk(quad, size+0.3, size+1, 40, 1)
            glEnable(GL_LIGHTING)

        glPopMatrix()
        angles[name] += spd*speed

    moon_angle += 2*speed

    pygame.display.flip()

pygame.quit()
