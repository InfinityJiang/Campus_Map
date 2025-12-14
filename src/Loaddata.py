import pickle
import sys
from HashMap import HashMap

sys.setrecursionlimit(10000000)


def dfs(x, cost):
    mymap[(ori, x)].append((temp.copy(), cost))
    for i, j in table[x]:
        if not vis[i]:
            vis[i] = True
            temp.append(i)
            dfs(i, cost + j)
            temp.pop()
            vis[i] = False


SCALE = 0.65156853729882650681169151675877  # m/px
with open('verts.txt', 'r', encoding='utf8') as f:
    verts = f.readlines()
verts = map(lambda x: x.split(), verts)
verts = list(map(lambda x: [x[0], int(x[1]), int(x[2])], verts))
places = [v for v in verts if '场' in v[0]]
canteens = [v for v in verts if '食堂' in v[0]]
v = HashMap()
for i, j in enumerate(verts):
    v[j[0]] = i
with open('edges.txt', 'r', encoding='utf8') as f:
    edges = f.readlines()
edges = map(lambda x: x.split(), edges)
edges = list(map(lambda x: [int(x[0]), int(x[1])], edges))
table = [[] for i in range(len(verts))]  # 邻接表
for i, j in edges:
    v1, v2 = verts[i], verts[j]
    weight = int((((v1[1] - v2[1])**2 + (v1[2] - v2[2])**2)**0.5) * SCALE)
    table[i].append((j, weight))
    table[j].append((i, weight))
mymap = HashMap()
vis = [False] * len(verts)
for i in range(len(verts)):
    for j in range(len(verts)):
        mymap[(i, j)] = []
    ori = i
    temp = [i]  # 存储路径
    vis[ori] = True
    dfs(i, 0)
    vis[ori] = False
    for j in range(len(verts)):
        mymap[(i, j)].sort(key=lambda x: x[1])

with open('mapdata.pickle', 'wb') as fp:
    pickle.dump(verts, fp)
    pickle.dump(edges, fp)
    pickle.dump(places, fp)
    pickle.dump(canteens, fp)
    pickle.dump(v, fp)
    pickle.dump(mymap, fp)
print('数据初始化成功!')
