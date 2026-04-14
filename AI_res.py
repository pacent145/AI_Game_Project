import pygame, heapq, random

pygame.init()
random.seed()

CELL=50
ROWS=10
COLS=10
WIDTH=COLS*CELL
HEIGHT=ROWS*CELL

screen=pygame.display.set_mode((WIDTH,HEIGHT))
clock=pygame.time.Clock()

grid=[[0]*COLS for _ in range(ROWS)]

agent=[0,0]

fires=[(4,4),(5,5)]
for f in fires:
    grid[f[0]][f[1]]=2

def random_goal():
    while True:
        r=random.randint(0,ROWS-1)
        c=random.randint(0,COLS-1)
        if grid[r][c]!=2 and [r,c]!=agent:
            return (r,c)

goal=random_goal()

ai_mode=False

def heuristic(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])

def astar(start,goal):
    open=[]
    heapq.heappush(open,(0,start))
    came={}
    g={start:0}

    while open:
        _,cur=heapq.heappop(open)

        if cur==goal:
            path=[]
            while cur in came:
                path.append(cur)
                cur=came[cur]
            path.append(start)
            path.reverse()
            return path

        r,c=cur
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc=r+dr,c+dc
            if 0<=nr<ROWS and 0<=nc<COLS and grid[nr][nc]!=2:
                nxt=(nr,nc)
                newg=g[cur]+1
                if newg<g.get(nxt,9999):
                    g[nxt]=newg
                    f=newg+heuristic(nxt,goal)
                    heapq.heappush(open,(f,nxt))
                    came[nxt]=cur
    return []

def spread_fire():
    global fires
    new=[]
    for r,c in fires:
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr,nc=r+dr,c+dc
            if 0<=nr<ROWS and 0<=nc<COLS and grid[nr][nc]==0:
                if random.random()<0.3:
                    new.append((nr,nc))
    for n in new:
        grid[n[0]][n[1]]=2
    fires+=new

def draw():
    for r in range(ROWS):
        for c in range(COLS):
            rect=(c*CELL,r*CELL,CELL,CELL)
            if (r,c)==tuple(agent):
                pygame.draw.rect(screen,(0,0,255),rect)
            elif (r,c)==goal:
                pygame.draw.rect(screen,(0,255,0),rect)
            elif grid[r][c]==2:
                pygame.draw.rect(screen,(255,0,0),rect)
            else:
                pygame.draw.rect(screen,(30,30,30),rect)
            pygame.draw.rect(screen,(50,50,50),rect,1)

path=[]
step=0
timer=0
running=True

while running:
    dt=clock.tick(10)
    timer+=dt

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            running=False

        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_a:
                ai_mode=not ai_mode

            if not ai_mode:
                if e.key==pygame.K_UP:
                    agent[0]=max(0,agent[0]-1)
                if e.key==pygame.K_DOWN:
                    agent[0]=min(ROWS-1,agent[0]+1)
                if e.key==pygame.K_LEFT:
                    agent[1]=max(0,agent[1]-1)
                if e.key==pygame.K_RIGHT:
                    agent[1]=min(COLS-1,agent[1]+1)

        if e.type==pygame.MOUSEBUTTONDOWN:
            mx,my=e.pos
            c=mx//CELL
            r=my//CELL

            if e.button==1:
                grid[r][c]=2
                fires.append((r,c))

            if e.button==3:
                grid[r][c]=0
                if (r,c) in fires:
                    fires.remove((r,c))

    if ai_mode and tuple(agent)!=goal:
        if not path or step>=len(path):
            path=astar(tuple(agent),goal)
            step=0

        if path:
            agent=list(path[step])
            step+=1

    if tuple(agent)==goal:
        goal=random_goal()
        path=[]
        step=0

    if timer>1000:
        spread_fire()
        timer=0

    screen.fill((0,0,0))
    draw()
    pygame.display.flip()

pygame.quit()