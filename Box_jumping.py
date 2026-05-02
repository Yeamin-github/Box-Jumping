from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random

# ───── GAME STATE ─────
lane = 0
y = 1
vy = 0

game_over = False

speed = 0.35
score = 0

obs_z = -40
obs_lane = 0

coins = []
stars = []

# ───── INIT STARS (NO FLICKER FIX) ─────
def init_stars():
    global stars
    stars = []
    for i in range(250):
        stars.append([
            random.uniform(-10, 10),
            random.uniform(0, 10),
            random.uniform(-100, 5)
        ])

init_stars()


# ───── INIT COINS ─────
def init_coins():
    return [[random.choice([-1, 0, 1]), 1, -i * 15] for i in range(6)]

coins = init_coins()


# ───── RESET ─────
def reset():
    global lane, y, vy, game_over, speed, score, obs_z, obs_lane, coins

    lane = 0
    y = 1
    vy = 0
    game_over = False
    speed = 0.35
    score = 0

    obs_z = -40
    obs_lane = random.choice([-1, 0, 1])

    coins = init_coins()


# ───── INIT OPENGL ─────
def init():
    glClearColor(0.0, 0.0, 0.05, 1)
    glEnable(GL_DEPTH_TEST)
    glPointSize(2)


# ───── SPACE BACKGROUND (SMOOTH) ─────
def draw_background():
    glColor3f(0.2, 0.8, 1.0)
    glBegin(GL_POINTS)
    for s in stars:
        glVertex3f(s[0], s[1], s[2])
    glEnd()


# ───── DRAGON ─────
wing_angle = 0
wing_dir = 1

def dragon():
    global wing_angle, wing_dir

    wing_angle += wing_dir * 2
    if wing_angle > 20 or wing_angle < -20:
        wing_dir *= -1

    glColor3f(0.1, 0.9, 0.3)
    glPushMatrix()
    glTranslatef(lane * 2, y, 0)

    glutSolidCube(0.8)

    # wings
    glPushMatrix()
    glTranslatef(-0.6, 0.2, 0)
    glRotatef(wing_angle, 0, 0, 1)
    glScalef(0.5, 0.1, 1)
    glutSolidCube(1)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.6, 0.2, 0)
    glRotatef(-wing_angle, 0, 0, 1)
    glScalef(0.5, 0.1, 1)
    glutSolidCube(1)
    glPopMatrix()

    glPopMatrix()


# ───── OBSTACLE ─────
def obstacle():
    glColor3f(1, 0.1, 0.1)
    glPushMatrix()
    glTranslatef(obs_lane * 2, 0.5, obs_z)
    glutSolidCube(1.2)
    glPopMatrix()


# ───── COIN ─────
def coin(x, y, z):
    glColor3f(1, 0.85, 0)
    glPushMatrix()
    glTranslatef(x * 2, y, z)
    glutSolidCube(0.3)
    glPopMatrix()


# ───── GROUND ─────
def ground():
    glColor3f(0.05, 0.4, 0.15)
    glBegin(GL_QUADS)
    glVertex3f(-5, 0, 5)
    glVertex3f(5, 0, 5)
    glVertex3f(5, 0, -100)
    glVertex3f(-5, 0, -100)
    glEnd()


# ───── DISPLAY ─────
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(0, 5, 10,
              0, 1, -20,
              0, 1, 0)

    draw_background()
    ground()
    dragon()
    obstacle()

    for c in coins:
        coin(c[0], c[1], c[2])

    # SCORE
    glColor3f(0.0, 1.0, 1.0)
    glRasterPos3f(-4, 4, -5)
    for ch in f"Score: {score}":
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

    # GAME OVER
    if game_over:
        glColor3f(1, 0, 0)
        glRasterPos3f(-2, 2, -5)
        for ch in "GAME OVER":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

        glRasterPos3f(-3, 1.5, -5)
        for ch in "Press R to Restart":
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

    glutSwapBuffers()


# ───── UPDATE STARS ─────
def update_stars():
    for s in stars:
        s[2] += speed * 0.3
        if s[2] > 5:
            s[2] = -100
            s[0] = random.uniform(-10, 10)
            s[1] = random.uniform(0, 10)


# ───── UPDATE GAME ─────
def update(value):
    global obs_z, obs_lane, speed, score, y, vy, game_over, lane

    if not game_over:

        obs_z += speed * 2

        for c in coins:
            c[2] += speed * 2

            if c[2] > 5:
                c[2] = -80
                c[0] = random.choice([-1, 0, 1])

        vy -= 0.015
        y += vy

        if y < 1:
            y = 1
            vy = 0

        if obs_z > 5:
            obs_z = -60
            obs_lane = random.choice([-1, 0, 1])
            score += 1
            speed += 0.01

        # coin collect (5 points)
        for c in coins:
            if abs(c[2]) < 1 and c[0] == lane and y <= 2:
                score += 5
                c[2] = -80
                c[0] = random.choice([-1, 0, 1])

        if abs(obs_z) < 1 and obs_lane == lane and y < 2:
            game_over = True

        update_stars()

    glutPostRedisplay()
    glutTimerFunc(16, update, 0)


# ───── KEYBOARD ─────
def keyboard(key, x, y_mouse):
    global lane, vy, y

    k = key.decode("utf-8")

    if k == 'a' and lane > -1:
        lane -= 1
    elif k == 'd' and lane < 1:
        lane += 1
    elif k == ' ':
        if y <= 1:
            vy = 0.3
    elif k == 'r':
        reset()
    elif k == '\x1b':
        exit()


# ───── RESHAPE ─────
def reshape(w, h):
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, w / h, 1, 100)
    glMatrixMode(GL_MODELVIEW)


# ───── MAIN ─────
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(800, 600)
    glutCreateWindow(b"Dragon Space Runner - FINAL STABLE")

    init()

    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutReshapeFunc(reshape)
    glutTimerFunc(16, update, 0)

    glutMainLoop() 

main()