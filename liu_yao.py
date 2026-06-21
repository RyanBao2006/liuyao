import random
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from zhdate import ZhDate   # 需要安装：pip install zhdate

# ======================== 六爻核心数据 ========================
# 八卦序号与名称、五行
BAGUA = [
    (1, "乾", "金"), (2, "兑", "金"), (3, "离", "火"), (4, "震", "木"),
    (5, "巽", "木"), (6, "坎", "水"), (7, "艮", "土"), (8, "坤", "土")
]
# 六十四卦表 [上卦序号][下卦序号] -> 卦名
GUA_NAMES = [
    [ "",    "",    "",    "",    "",    "",    "",    "",    "" ],
    [ "", "乾为天", "天泽履", "天火同人", "天雷无妄", "天风姤", "天水讼", "天山遁", "天地否" ],
    [ "", "泽天夬", "兑为泽", "泽火革", "泽雷随", "泽风大过", "泽水困", "泽山咸", "泽地萃" ],
    [ "", "火天大有", "火泽睽", "离为火", "火雷噬嗑", "火风鼎", "火水未济", "火山旅", "火地晋" ],
    [ "", "雷天大壮", "雷泽归妹", "雷火丰", "震为雷", "雷风恒", "雷水解", "雷山小过", "雷地豫" ],
    [ "", "风天小畜", "风泽中孚", "风火家人", "风雷益", "巽为风", "风水涣", "风山渐", "风地观" ],
    [ "", "水天需", "水泽节", "水火既济", "水雷屯", "水风井", "坎为水", "水山蹇", "水地比" ],
    [ "", "山天大畜", "山泽损", "山火贲", "山雷颐", "山风蛊", "山水蒙", "艮为山", "山地剥" ],
    [ "", "地天泰", "地泽临", "地火明夷", "地雷复", "地风升", "地水师", "地山谦", "坤为地" ]
]

# 八宫卦表：每宫8个卦（本宫、一世、二世、三世、四世、五世、游魂、归魂）
# 格式：宫名 -> [(卦名, 世爻位置), ...]  世爻位置：1初爻~6上爻，游魂为4，归魂为3
EIGHT_PALACES = {
    "乾": [("乾为天", 6), ("天风姤", 1), ("天山遁", 2), ("天地否", 3), ("风地观", 4), ("山地剥", 5), ("火地晋", 4), ("火天大有", 3)],
    "兑": [("兑为泽", 6), ("泽水困", 1), ("泽地萃", 2), ("泽山咸", 3), ("水山蹇", 4), ("地山谦", 5), ("雷山小过", 4), ("雷泽归妹", 3)],
    "离": [("离为火", 6), ("火山旅", 1), ("火风鼎", 2), ("火水未济", 3), ("山水蒙", 4), ("风水涣", 5), ("天水讼", 4), ("天火同人", 3)],
    "震": [("震为雷", 6), ("雷地豫", 1), ("雷水解", 2), ("雷风恒", 3), ("地风升", 4), ("水风井", 5), ("泽风大过", 4), ("泽雷随", 3)],
    "巽": [("巽为风", 6), ("风天小畜", 1), ("风火家人", 2), ("风雷益", 3), ("天雷无妄", 4), ("火雷噬嗑", 5), ("山雷颐", 4), ("山风蛊", 3)],
    "坎": [("坎为水", 6), ("水泽节", 1), ("水雷屯", 2), ("水火既济", 3), ("泽火革", 4), ("雷火丰", 5), ("地火明夷", 4), ("地水师", 3)],
    "艮": [("艮为山", 6), ("山火贲", 1), ("山天大畜", 2), ("山泽损", 3), ("火泽睽", 4), ("天泽履", 5), ("风泽中孚", 4), ("风山渐", 3)],
    "坤": [("坤为地", 6), ("地雷复", 1), ("地泽临", 2), ("地天泰", 3), ("雷天大壮", 4), ("泽天夬", 5), ("水天需", 4), ("水地比", 3)]
}
# 建立卦名 -> (宫名, 世爻位置) 的映射
GUA_PALACE = {}
for palace, guas in EIGHT_PALACES.items():
    for gua_name, shi_pos in guas:
        GUA_PALACE[gua_name] = (palace, shi_pos)

# 八卦纳地支（阳卦顺排，阴卦逆排）
# 格式：卦名 -> [初爻地支, 二爻, 三爻, 四爻, 五爻, 上爻]
NAZHI = {
    "乾": ["子", "寅", "辰", "午", "申", "戌"],
    "震": ["子", "寅", "辰", "午", "申", "戌"],   # 震同乾
    "坎": ["寅", "辰", "午", "申", "戌", "子"],
    "艮": ["辰", "午", "申", "戌", "子", "寅"],
    "坤": ["未", "巳", "卯", "丑", "亥", "酉"],
    "巽": ["丑", "亥", "酉", "未", "巳", "卯"],
    "离": ["卯", "丑", "亥", "酉", "未", "巳"],
    "兑": ["巳", "卯", "丑", "亥", "酉", "未"],
}
# 地支五行
DIZHI_WUXING = {"寅":"木","卯":"木","巳":"火","午":"火","申":"金","酉":"金","亥":"水","子":"水","辰":"土","戌":"土","丑":"土","未":"土"}
# 地支顺序（用于六冲等）
DIZHI_LIST = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
# 天干五行与六兽
TIANGAN_WUXING = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
LIUSHOU = {0:"青龙",1:"朱雀",2:"勾陈",3:"螣蛇",4:"白虎",5:"玄武"}  # 按日干顺序：甲乙青龙，丙丁朱雀，戊勾陈，己螣蛇，庚辛白虎，壬癸玄武

# 简化卦辞（仅做演示，实际可扩展）
GUA_CI = {
    "乾为天": "元亨利贞。", "坤为地": "元亨，利牝马之贞。", "水雷屯": "元亨利贞。勿用有攸往。",
    "山水蒙": "亨。匪我求童蒙，童蒙求我。", "天水讼": "有孚窒惕，中吉，终凶。", "地水师": "贞丈人吉，无咎。",
    "火天大有": "元亨。", "泽天夬": "扬于王庭，孚号有厉。", # 其他卦可自行补充
}
# 简化爻辞（仅演示）
YAO_CI = {
    ("乾为天", 1): "潜龙勿用。", ("乾为天", 2): "见龙在田，利见大人。", ("乾为天", 3): "君子终日乾乾，夕惕若厉。",
    ("坤为地", 1): "履霜，坚冰至。", ("坤为地", 2): "直方大，不习无不利。",
    # 更多可自行添加
}
# ======================== 六爻核心类 ========================
class LiuYaoCore:
    def __init__(self, lunar_year, lunar_month, lunar_day, hour_branch):
        """
        lunar_year, lunar_month, lunar_day: 农历年、月、日（整数）
        hour_branch: 时辰地支（字符串，如'子','丑'...）
        """
        self.lunar_year = lunar_year
        self.lunar_month = lunar_month
        self.lunar_day = lunar_day
        self.hour_branch = hour_branch
        # 计算月建（地支，不考虑节气，直接用地支）
        month_branch_map = {1:"寅",2:"卯",3:"辰",4:"巳",5:"午",6:"未",7:"申",8:"酉",9:"戌",10:"亥",11:"子",12:"丑"}
        self.month_branch = month_branch_map[lunar_month]
        # 计算日干支（使用公式，从公历日期推算，这里需要公历日期，我们通过zhdate获取公历）
        # 为了计算日干支，先通过农历日期得到公历日期
        try:
            zhdate = ZhDate(lunar_year, lunar_month, lunar_day)
            self.gongli = zhdate.to_datetime()
        except:
            # 如果转换失败，使用当前日期近似
            self.gongli = datetime.now()
        self.day_gan, self.day_zhi = self._get_day_ganzhi(self.gongli)
        # 日干用于六兽
        self.day_gan = self.day_gan
        # 存储本卦、变卦信息
        self.ben_gua_name = None
        self.bian_gua_name = None
        self.ben_yao_symbols = []   # 本卦六爻符号列表（⚊/⚋）
        self.bian_yao_symbols = []  # 变卦六爻符号
        self.change_positions = []  # 动爻位置（1~6）
        self.yao_info = []          # 本卦各爻详细信息：[(地支,六亲,六兽,世应,是否动爻), ...]

    def _get_day_ganzhi(self, dt):
        """根据公历日期计算日干支（简化公式，仅用于演示）"""
        # 公式：日干支基数 = (年尾二位数+7)*5+15+(年尾二位数+19)/4，然后计算该日期是当年的第几天
        year = dt.year
        month = dt.month
        day = dt.day
        # 仅适用于1900-2100年
        if year >= 1900:
            base = (year % 100 + 7) * 5 + 15 + (year % 100 + 19) // 4
        else:
            base = 0
        # 计算闰年2月天数
        leap = 1 if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0 else 0
        month_days = [31, 28+leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        day_count = sum(month_days[:month-1]) + day
        total = base + day_count
        gan_index = total % 10
        zhi_index = total % 12
        ganzhi_list = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
        zhizhi_list = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
        return ganzhi_list[gan_index-1], zhizhi_list[zhi_index-1]

    def shake_coins(self):
        """模拟摇卦，生成本卦和变卦"""
        original = []  # 存放(数值, 符号, 是否动爻)
        for _ in range(6):
            coins = [random.choice([0,1]) for _ in range(3)]  # 1=正面(字)，0=反面(花)
            total = sum(coins) * 3 + (3 - sum(coins)) * 2
            if total == 6:
                original.append((6, "⚋", True))   # 老阴，动
            elif total == 7:
                original.append((7, "⚊", False))  # 少阳
            elif total == 8:
                original.append((8, "⚋", False))  # 少阴
            else:  # 9
                original.append((9, "⚊", True))   # 老阳，动
        # 本卦符号
        self.ben_yao_symbols = [item[1] for item in original]
        self.ben_gua_name = self._get_gua_name(self.ben_yao_symbols)
        # 变卦
        self.change_positions = []
        bian_yao = []
        for i, (val, sym, change) in enumerate(original):
            if change:
                self.change_positions.append(i+1)
                bian_yao.append("⚊" if sym == "⚋" else "⚋")
            else:
                bian_yao.append(sym)
        self.bian_yao_symbols = bian_yao
        if self.change_positions:
            self.bian_gua_name = self._get_gua_name(self.bian_yao_symbols)
        else:
            self.bian_gua_name = None

    def _get_gua_name(self, yao_symbols):
        """根据六爻符号获取卦名"""
        def trigram(sym3):
            bits = [1 if s == "⚊" else 0 for s in sym3]
            num = bits[0] + bits[1]*2 + bits[2]*4
            map_num = [8,4,6,2,7,3,5,1]
            return map_num[num]
        lower = trigram(yao_symbols[0:3])
        upper = trigram(yao_symbols[3:6])
        return GUA_NAMES[upper][lower]

    def _get_gua_wuxing(self, gua_name):
        """获取卦的宫位五行"""
        palace, _ = GUA_PALACE.get(gua_name, ("",0))
        for idx, name, wuxing in BAGUA:
            if name == palace:
                return wuxing
        return ""

    def _get_shiying(self, gua_name):
        """获取世爻和应爻位置（1-6）"""
        palace, shi = GUA_PALACE.get(gua_name, ("",0))
        ying = shi + 3
        if ying > 6:
            ying -= 6
        return shi, ying

    def _get_liuqin(self, yao_dizhi, gua_wuxing):
        """根据爻地支五行和卦宫五行，返回六亲"""
        # 五行生克关系：我（卦宫）为基准
        wuxing_map = {"木":0, "火":1, "土":2, "金":3, "水":4}
        # 生我者父母，我生者子孙，克我者官鬼，我克者妻财，比和者兄弟
        yao_wuxing = DIZHI_WUXING[yao_dizhi]
        idx_gua = wuxing_map[gua_wuxing]
        idx_yao = wuxing_map[yao_wuxing]
        # 计算关系（循环相生相克）
        if idx_gua == idx_yao:
            return "兄弟"
        # 我生：木火土金水，顺序后一位
        if (idx_gua + 1) % 5 == idx_yao:
            return "子孙"
        # 生我：前一位
        if (idx_gua - 1) % 5 == idx_yao:
            return "父母"
        # 克我：官鬼（克我者）
        if (idx_gua - 2) % 5 == idx_yao or (idx_gua + 3) % 5 == idx_yao:
            return "官鬼"
        # 我克：妻财
        return "妻财"

    def _get_liushou(self):
        """根据日干返回六兽列表（按爻位顺序）"""
        # 日干对应六兽起始索引
        start_index = 0
        if self.day_gan in ["甲","乙"]:
            start_index = 0
        elif self.day_gan in ["丙","丁"]:
            start_index = 1
        elif self.day_gan == "戊":
            start_index = 2
        elif self.day_gan == "己":
            start_index = 3
        elif self.day_gan in ["庚","辛"]:
            start_index = 4
        else:  # 壬癸
            start_index = 5
        # 六兽按初爻到上爻顺序依次排
        result = []
        for i in range(6):
            result.append(LIUSHOU[(start_index + i) % 6])
        return result

    def najia(self):
        """纳甲：为本卦各爻纳地支、定六亲、六兽、世应"""
        if not self.ben_gua_name:
            return
        # 1. 获取本卦上下卦的地支序列
        # 先分解本卦的上卦和下卦名
        def get_trigram_name(gua_name):
            for up in range(1,9):
                for low in range(1,9):
                    if GUA_NAMES[up][low] == gua_name:
                        return BAGUA[up-1][1], BAGUA[low-1][1]
            return "", ""
        shang_gua, xia_gua = get_trigram_name(self.ben_gua_name)
        # 纳地支
        dizhi_list = NAZHI[xia_gua] + NAZHI[shang_gua]  # 初爻到上爻
        # 2. 卦宫五行（用于六亲）
        gua_wuxing = self._get_gua_wuxing(self.ben_gua_name)
        # 3. 世应位置
        shi_pos, ying_pos = self._get_shiying(self.ben_gua_name)
        # 4. 六兽
        liushou_list = self._get_liushou()
        # 5. 组装每爻信息
        self.yao_info = []
        for i in range(6):
            dizhi = dizhi_list[i]
            liuqin = self._get_liuqin(dizhi, gua_wuxing)
            liushou = liushou_list[i]
            shiying = ""
            if i+1 == shi_pos:
                shiying = "世"
            elif i+1 == ying_pos:
                shiying = "应"
            is_dong = (i+1 in self.change_positions)
            self.yao_info.append({
                "爻位": i+1,
                "符号": self.ben_yao_symbols[i],
                "地支": dizhi,
                "六亲": liuqin,
                "六兽": liushou,
                "世应": shiying,
                "动爻": is_dong
            })
    
    def get_ci(self):
        """获取卦辞和动爻爻辞"""
        ci = {}
        ci["卦辞"] = GUA_CI.get(self.ben_gua_name, "暂无卦辞。")
        # 动爻爻辞
        ci["爻辞"] = []
        for pos in self.change_positions:
            key = (self.ben_gua_name, pos)
            ci["爻辞"].append(f"第{pos}爻：{YAO_CI.get(key, '暂无爻辞。')}")
        return ci

# ======================== GUI界面 ========================
class LiuYaoGUI:
    def __init__(self, root):
        self.root = root
        root.title("六爻排盘（纳甲完整版）")
        root.geometry("900x750")
        # 农历日期输入框架
        frame_time = tk.LabelFrame(root, text="起卦时间（农历）", padx=5, pady=5)
        frame_time.pack(fill="x", padx=10, pady=5)
        # 年
        tk.Label(frame_time, text="年:").grid(row=0, column=0, padx=5)
        self.year_var = tk.StringVar()
        self.year_combo = ttk.Combobox(frame_time, textvariable=self.year_var, values=list(range(1900, 2101)), width=6)
        self.year_combo.grid(row=0, column=1, padx=5)
        self.year_combo.set(datetime.now().year)
        # 月
        tk.Label(frame_time, text="月:").grid(row=0, column=2, padx=5)
        self.month_var = tk.StringVar()
        self.month_combo = ttk.Combobox(frame_time, textvariable=self.month_var, values=list(range(1,13)), width=4)
        self.month_combo.grid(row=0, column=3, padx=5)
        self.month_combo.set(datetime.now().month)
        # 日
        tk.Label(frame_time, text="日:").grid(row=0, column=4, padx=5)
        self.day_var = tk.StringVar()
        self.day_combo = ttk.Combobox(frame_time, textvariable=self.day_var, values=list(range(1,32)), width=4)
        self.day_combo.grid(row=0, column=5, padx=5)
        self.day_combo.set(datetime.now().day)
        # 时辰
        tk.Label(frame_time, text="时辰:").grid(row=0, column=6, padx=5)
        shichen = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
        self.hour_var = tk.StringVar()
        self.hour_combo = ttk.Combobox(frame_time, textvariable=self.hour_var, values=shichen, width=4)
        self.hour_combo.grid(row=0, column=7, padx=5)
        self.hour_combo.set("子")
        # 当前时间按钮
        def set_current_time():
            now = datetime.now()
            try:
                zh = ZhDate.today()
                self.year_combo.set(zh.year)
                self.month_combo.set(zh.month)
                self.day_combo.set(zh.day)
                # 时辰根据当前小时
                hour = now.hour
                hour_map = {23:"子",0:"子",1:"丑",2:"丑",3:"寅",4:"寅",5:"卯",6:"卯",7:"辰",8:"辰",9:"巳",10:"巳",11:"午",12:"午",13:"未",14:"未",15:"申",16:"申",17:"酉",18:"酉",19:"戌",20:"戌",21:"亥",22:"亥"}
                self.hour_combo.set(hour_map[hour])
            except:
                messagebox.showwarning("提示", "无法自动获取农历，请手动输入。")
        tk.Button(frame_time, text="当前时间", command=set_current_time).grid(row=0, column=8, padx=10)
        # 起卦按钮
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        self.qi_gua_btn = tk.Button(btn_frame, text="开始摇卦", command=self.qi_gua, bg="lightblue", font=("黑体",12))
        self.qi_gua_btn.pack()
        # 结果显示区域
        self.result_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=100, height=40, font=("宋体",10))
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)

    def qi_gua(self):
        # 获取农历时间
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = int(self.day_var.get())
            hour = self.hour_var.get()
        except:
            messagebox.showerror("错误", "请输入有效的农历日期")
            return
        # 校验农历日期合法性
        try:
            ZhDate(year, month, day)
        except:
            messagebox.showerror("错误", "农历日期不存在，请重新输入")
            return
        # 创建核心对象
        core = LiuYaoCore(year, month, day, hour)
        # 摇卦
        core.shake_coins()
        # 纳甲排盘
        core.najia()
        # 获取辞
        ci = core.get_ci()
        # 显示结果
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "========== 六爻排盘结果 ==========\n")
        self.result_text.insert(tk.END, f"起卦时间：农历{year}年{month}月{day}日 {hour}时\n")
        self.result_text.insert(tk.END, f"月建：{core.month_branch}月  日干支：{core.day_gan}{core.day_zhi}\n\n")
        
        self.result_text.insert(tk.END, f"本卦：{core.ben_gua_name}\n")
        self.result_text.insert(tk.END, f"变卦：{core.bian_gua_name if core.bian_gua_name else '无动爻（静卦）'}\n")
        self.result_text.insert(tk.END, f"动爻：{core.change_positions if core.change_positions else '无'}\n\n")
        
        self.result_text.insert(tk.END, "【本卦六爻详解】\n")
        self.result_text.insert(tk.END, "爻位\t符号\t地支\t六亲\t六兽\t世应\t动爻\n")
        for info in core.yao_info:
            line = f"{info['爻位']}\t{info['符号']}\t{info['地支']}\t{info['六亲']}\t{info['六兽']}\t{info['世应']}\t{'是' if info['动爻'] else '否'}\n"
            self.result_text.insert(tk.END, line)
        self.result_text.insert(tk.END, "\n【卦辞】\n")
        self.result_text.insert(tk.END, ci["卦辞"] + "\n")
        if ci["爻辞"]:
            self.result_text.insert(tk.END, "\n【动爻爻辞】\n")
            for c in ci["爻辞"]:
                self.result_text.insert(tk.END, c + "\n")
        # 变卦信息（简化）
        if core.bian_gua_name:
            self.result_text.insert(tk.END, f"\n【变卦】{core.bian_gua_name}\n")
            # 获取变卦的上下卦，简要展示
            shang_gua, xia_gua = "", ""
            for up in range(1,9):
                for low in range(1,9):
                    if GUA_NAMES[up][low] == core.bian_gua_name:
                        shang_gua = BAGUA[up-1][1]
                        xia_gua = BAGUA[low-1][1]
                        break
            if shang_gua and xia_gua:
                self.result_text.insert(tk.END, f"上卦{shang_gua}，下卦{xia_gua}\n")
        self.result_text.insert(tk.END, "\n注：本程序为简化版纳甲，仅供学习参考。")

# ======================== 主程序 ========================
if __name__ == "__main__":
    root = tk.Tk()
    app = LiuYaoGUI(root)
    root.mainloop()