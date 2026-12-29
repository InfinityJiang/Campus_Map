import wx
import cv2
import numpy as np
import PIL.ImageDraw, PIL.ImageFont
import os
import pickle
import time


class MapFrame(wx.Frame):  # 程序类，包含了所有需要用的方法

    def __init__(self, *args, **kw):
        super(MapFrame, self).__init__(*args, **kw)  # 继承wx.Frame，以便使用一些其中的成员和方法

        self.temp = []
        self.initUI()
        self.load_data()
        self.im = self.original_im = cv2.imread('map.png')

        self.scale_factor = 1.0  # 缩放比例
        self.draw_elements()
        self.update(self.im)

    def initUI(self):
        # 创建主面板和主sizer
        self.panel = wx.Panel(self)
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)

        # 创建可滚动窗口和滚动条
        self.scroll = wx.ScrolledWindow(self.panel)
        self.scroll.SetScrollbars(1, 1, 6000, 4000)
        self.scroll_sizer = wx.BoxSizer(wx.VERTICAL)
        self.scroll.SetSizer(self.scroll_sizer)
        self.main_sizer.Add(self.scroll, 1, wx.EXPAND)

        # 创建图像
        self.image_panel = wx.Panel(self.scroll)
        self.image_sizer = wx.BoxSizer(wx.VERTICAL)
        self.image_panel.SetSizer(self.image_sizer)
        self.image_bitmap = wx.StaticBitmap(self.image_panel)
        self.image_sizer.Add(self.image_bitmap, 1, wx.EXPAND)
        self.scroll_sizer.Add(self.image_panel, 1, wx.EXPAND)  # 把图像放入滚动条内

        # 创建列表框（用于显示并选择路径）
        self.listbox = wx.ListBox(self.panel)
        self.listbox.Bind(wx.EVT_LISTBOX, self.choose_path)
        self.main_sizer.Add(self.listbox, 0, wx.EXPAND)

        # 创建起点和终点文本框
        self.control_sizer = wx.GridBagSizer(10, 10)  # 创建一个GridBag sizer，用于放置控件，具有10x10的网格
        self.label1 = wx.StaticText(self.panel, label="起点")
        self.text_box1 = wx.TextCtrl(self.panel)
        self.label2 = wx.StaticText(self.panel, label="终点")
        self.text_box2 = wx.TextCtrl(self.panel)
        self.control_sizer.Add(self.label1, pos=(0, 0), flag=wx.EXPAND)
        self.control_sizer.Add(self.text_box1, pos=(0, 1), flag=wx.EXPAND)
        self.control_sizer.Add(self.label2, pos=(1, 0), flag=wx.EXPAND)
        self.control_sizer.Add(self.text_box2, pos=(1, 1), flag=wx.EXPAND)
        self.control_sizer.AddGrowableCol(1)  # 使文本框扩展至整行
        self.main_sizer.Add(self.control_sizer, 0, wx.EXPAND)  # 将control_sizer添加到主sizer中

        # 创建第二排按钮
        self.button_sizer = wx.BoxSizer(wx.HORIZONTAL)  # 创建一个水平方向的box sizer，用于放置按钮
        self.button_zoom_in = wx.Button(self.panel, label="放大")  # 创建按钮，绑定事件，加入按钮sizer
        self.button_zoom_in.Bind(wx.EVT_BUTTON, self.zoom_in)
        self.button_zoom_out = wx.Button(self.panel, label="缩小")
        self.button_zoom_out.Bind(wx.EVT_BUTTON, self.zoom_out)
        self.button1 = wx.Button(self.panel, label="查找所有路径")
        self.button1.Bind(wx.EVT_BUTTON, self.find_all_paths)
        self.button2 = wx.Button(self.panel, label="显示最短路径")
        self.button2.Bind(wx.EVT_BUTTON, self.show_shortest_path)
        self.button_nearest_place = wx.Button(self.panel, label="最近的操场")
        self.button_nearest_place.Bind(wx.EVT_BUTTON, self.find_nearest_place)
        self.button_nearest_canteen = wx.Button(self.panel, label="最近的食堂")
        self.button_nearest_canteen.Bind(wx.EVT_BUTTON, self.find_nearest_canteen)
        self.button_sizer.Add(self.button_zoom_in, 1, wx.EXPAND)
        self.button_sizer.Add(self.button_zoom_out, 1, wx.EXPAND)
        self.button_sizer.Add(self.button1, 1, wx.EXPAND)
        self.button_sizer.Add(self.button2, 1, wx.EXPAND)
        self.button_sizer.Add(self.button_nearest_place, 1, wx.EXPAND)
        self.button_sizer.Add(self.button_nearest_canteen, 1, wx.EXPAND)
        self.main_sizer.Add(self.button_sizer, 0, wx.EXPAND)  # 将按钮sizer添加到主sizer中

        self.panel.SetSizer(self.main_sizer)  # 将主sizer设置为面板的sizer
        self.panel.Layout()  # 布局面板中的所有控件
        self.Show()  # 显示主窗口

    def draw_elements(self):  # 画出图中的点，圈和线
        for edge in self.edges:
            v1 = self.verts[edge[0]]
            v2 = self.verts[edge[1]]
            pt1 = (int(v1[1] * self.scale_factor), int(v1[2] * self.scale_factor))
            pt2 = (int(v2[1] * self.scale_factor), int(v2[2] * self.scale_factor))
            cv2.line(self.im, pt1, pt2, (255, 0, 0), 5)
        for i, vert in enumerate(self.verts):
            pt = (int(vert[1] * self.scale_factor), int(vert[2] * self.scale_factor))
            cv2.circle(self.im, pt, 20, (255, 0, 0), 3)
            self.add_chinese_text(str(i), (pt[0] - 10, pt[1] - 10), (255, 0, 255), 25)
            self.add_chinese_text(vert[0], (pt[0] - 15, pt[1] + 25), (255, 0, 255), 25)

    def add_chinese_text(self, text, position, textColor, textSize):  # 添加中文
        self.im = PIL.Image.fromarray(self.im)
        draw = PIL.ImageDraw.Draw(self.im)
        fontStyle = PIL.ImageFont.truetype('simsun.ttc', textSize, encoding='utf-8')
        draw.text(position, text, textColor, font=fontStyle, stroke_width=1)
        self.im = np.asarray(self.im)

    def update(self, im):  # 显示图片
        height, width = im.shape[:2]  # 得到尺寸
        image = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)  # 从BGR颜色空间转换为RGB颜色空间
        bitmap = wx.Bitmap.FromBuffer(width, height, image)  # 创建bitmap
        self.image_bitmap.SetBitmap(bitmap)  # 把图片放置在GUI中
        self.image_panel.Refresh()  # 更新画面
        self.image_panel.Layout()  # 调整布局

    def zoom_in(self, event):  # 放大
        self.scale_factor *= 1.1
        self.im = cv2.resize(self.original_im, None, fx=self.scale_factor, fy=self.scale_factor)
        self.draw_elements()  # 缩放后重新绘制元素
        self.update(self.im)

    def zoom_out(self, event):  # 缩小
        self.scale_factor *= 0.9
        self.im = cv2.resize(self.original_im, None, fx=self.scale_factor, fy=self.scale_factor)
        self.draw_elements()  # 缩放后重新绘制元素
        self.update(self.im)

    def load_data(self):  # 加载已经预处理好的数据
        with open('mapdata.pickle', 'rb') as fp:
            self.verts = pickle.load(fp)
            self.edges = pickle.load(fp)
            self.places = pickle.load(fp)
            self.canteens = pickle.load(fp)
            self.v = pickle.load(fp)
            self.mymap = pickle.load(fp)

    def get_text(self, flag):  # 读取文本，若不存在则给出提醒，flag表示是否读取终点，本函数返回True代表读取出现问题
        self.listbox.Clear()
        try:
            self.ori = self.v[self.text_box1.GetValue()]
        except KeyError:
            wx.MessageBox('起点不存在，请重新输入', '错误', wx.OK | wx.ICON_ERROR)
            return True
        if flag:
            try:
                self.dist = self.v[self.text_box2.GetValue()]
            except KeyError:
                wx.MessageBox('终点不存在，请重新输入', '错误', wx.OK | wx.ICON_ERROR)
                return True

    def find_all_paths(self, event):  # 把从起点到终点的所有路径加入列表框
        if self.get_text(True):
            return
        self.listbox.Clear()
        for i in range(len(self.mymap[(self.ori, self.dist)])):
            path_length = self.mymap[(self.ori, self.dist)][i][1]
            self.listbox.Append(f'路径 {i+1}: 长度 {path_length} 米')

    def choose_path(self, event):  # 显示选择的路径
        self.show_path_to(self.listbox.GetSelection())

    def show_shortest_path(self, event):  # 显示最短路径
        if self.get_text(True):
            return
        self.show_path_to()

    def find_nearest_place(self, event):  # 寻找最近操场
        if self.get_text(False):
            return
        nearest_place = min(self.places, key=lambda v: self.mymap[(self.ori, self.verts.index(v))][0][1])[0]
        self.dist = self.v[nearest_place]
        self.show_path_to()

    def find_nearest_canteen(self, event):  # 寻找最近餐厅
        if self.get_text(False):
            return
        nearest_canteen = min(self.canteens, key=lambda v: self.mymap[(self.ori, self.verts.index(v))][0][1])[0]
        self.dist = self.v[nearest_canteen]
        self.show_path_to()

    def show_path_to(self, j=0):  # 显示路径，默认是最短路径，有输入则显示第j+1短的路径
        self.temp = self.mymap[(self.ori, self.dist)][j]
        self.copyimage = self.im.copy()
        for i in range(len(self.temp[0]) - 1):
            pt1 = (
                int(self.verts[self.temp[0][i]][1] * self.scale_factor), int(self.verts[self.temp[0][i]][2] * self.scale_factor)
            )
            pt2 = (
                int(self.verts[self.temp[0][i + 1]][1] * self.scale_factor),
                int(self.verts[self.temp[0][i + 1]][2] * self.scale_factor)
            )
            cv2.line(self.copyimage, pt1, pt2, (0, 0, 255), 5)
            self.update(self.copyimage)
            time.sleep(0.3)


app = wx.App(False)
frame = MapFrame(None, title="校园地图", size=(800, 600))
app.MainLoop()
