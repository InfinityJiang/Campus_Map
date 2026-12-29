class Node(object):  # 节点，用于哈希表的链接

    def __init__(self, key, value):
        self.son = None
        self.key = key
        self.value = value


class HashMap(object):
    ##    本哈希表的用途如下：
    ##    1：输入起点终点（元组），输出所有路径与其长度
    ##    2：输入点的名称，返回点的序号
    def __init__(self):
        self.mod = 100007
        self.items = [Node(None, None) for i in range(self.mod)]

    def hash_value(self, x):  # 根据用途，x不是二元元组就是字符串
        if isinstance(x, tuple):
            ans = 44123 * x[0] + x[1]
        else:
            ans = 0
            for i, j in enumerate(x):
                ans += i * ord(j)
        return ans % self.mod

    def __setitem__(self, key, value):
        pos = self.hash_value(key)
        temp = self.items[pos]
        while temp.son != None:
            if temp.son.key == key:
                temp.son.value = value
                return
            temp = temp.son
        temp.son = Node(key, value)

    def __getitem__(self, key):
        pos = self.hash_value(key)
        temp = self.items[pos]
        while temp.son != None:
            if temp.son.key == key:
                return temp.son.value
            temp = temp.son
        raise KeyError


if __name__ == '__main__':  # 测试部分
    from random import randint
    import sys
    test_str = []
    test_tuple = []
    for i in range(10):
        temp = []
        for j in range(randint(5, 10)):
            temp.append(chr(randint(97, 122)))
        test_str.append((i, ''.join(temp)))
        test_tuple.append((i, (randint(1, 100), randint(1, 100))))
    try:
        test = HashMap()
    except Exception as e:
        print('创建失败', e)
        sys.exit()
    try:
        for i, j in test_str:
            test[j] = i
        for i, j in test_tuple:
            test[j] = i
    except Exception as e:
        print('数据输入失败', e)
        sys.exit()
    try:
        for i, j in test_str:
            assert test[j] == i
        for i, j in test_tuple:
            assert test[j] == i
    except Exception as e:
        print('数据查找失败', e)
        sys.exit()
    print('哈希表模块自检成功！')
