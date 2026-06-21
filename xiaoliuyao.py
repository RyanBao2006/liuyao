import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from zhdate import ZhDate   # 需要安装：pip install zhdate

# ======================== 小六爻核心数据 ========================
# 六个掌诀（顺序固定，从大安开始）
GUA_NAMES = ["大安", "留连", "速喜", "赤口", "小吉", "空亡"]

# 掌诀详解（吉凶、五行、方位、断辞等）
GUA_DETAIL = {
    "大安": {
        "吉凶": "大吉",
        "五行": "木",
        "方位": "东方",
        "断辞": "身未动时，属木青龙，凡事主数一、五、七。断曰：事事昌，求谋在东方，失物不远去，宅舍保安康。行人身未动，病者主无妨，将军回田野，仔细与推详。"
    },
    "留连": {
        "吉凶": "中凶",
        "五行": "水",
        "方位": "北方",
        "断辞": "卒未归时，属水玄武，凡谋事主二、八、十。断曰：事难成，求谋日未明，官事宜迟缓，去者未回程。失物南方见，急讨方称心，更须防口舌，人口且平平。"
    },
    "速喜": {
        "吉凶": "中吉",
        "五行": "火",
        "方位": "南方",
        "断辞": "人便至时，属火朱雀，凡事主三、六、九。断曰：喜来临，求财向南行，失物申午未，逢人路上寻。官事有福德，病者无祸侵，田宅六畜吉，行人有信音。"
    },
    "赤口": {
        "吉凶": "大凶",
        "五行": "金",
        "方位": "西方",
        "断辞": "主口舌时，属金白虎，凡事主四、七、十。断曰：失物急去寻，行人有惊慌，鸡犬多作怪，病者出西方。更防咒诅，恐怕染瘟殃。"
    },
    "小吉": {
        "吉凶": "大吉",
        "五行": "木",
        "方位": "东北",
        "断辞": "人来喜时，属木六合，凡事主一、五、七。断曰：行人立便至，交关甚是强，凡事皆和合，病者祈上苍。"
    },
    "空亡": {
        "吉凶": "大凶",
        "五行": "土",
        "方位": "中央",
        "断辞": "音信稀时，属土勾陈，凡事主三、六、九。断曰：事不长久，阴人多乖张，求财无利益，行人有灾殃。失物寻不见，官事主刑伤，病人逢暗鬼，祈禳保安康。"
    }
}

# ======================== 小六爻核心算法 ========================
def xiaoliuyao_from_numbers(num1, num2, num3):
    """
    根据三个数字（1~6或任意正整数）推算掌诀
    算法：从大安(0)开始，依次累加三个数字，模6取余
    参数：三个整数（通常取1~6，但任意正整数也可以）
    返回：掌诀名称（字符串）
    """
    # 将数字转换为偏移量（每个数字从当前位开始数，包含自身，所以步长=数字-1）
    # 标准算法：起点0，第一个数从0数到(num1-1)，落位index1；再从index1数(num2-1)步...
    # 简单做法：累加总数取模6
    total = num1 + num2 + num3 - 3   # 因为每个数包含自身起点
    index = total % 6
    return GUA_NAMES[index]

def xiaoliuyao_from_date(year, month, day, hour_branch):
    """
    根据农历年月日时起卦（月日时分别对应数字：月1~12，日1~30，时辰1~12）
    算法：月+日+时辰，累加取模6
    时辰数字：子1、丑2、寅3、卯4、辰5、巳6、午7、未8、申9、酉10、戌11、亥12
    """
    # 时辰字符串转数字
    hour_map = {"子":1,"丑":2,"寅":3,"卯":4,"辰":5,"巳":6,"午":7,"未":8,"申":9,"酉":10,"戌":11,"亥":12}
    hour_num = hour_map.get(hour_branch, 1)
    # 注意：月、日、时辰直接相加（不减去1），因为每个数字代表从起点走（数字-1）步
    # 但为统一，使用与上面相同的累加方法：偏移总量 = (月-1)+(日-1)+(时辰-1) = 月+日+时辰-3
    # 模6后与上面函数一致
    total = (month - 1) + (day - 1) + (hour_num - 1)
    index = total % 6
    return GUA_NAMES[index]

# ======================== 图形界面 ========================
class XiaoLiuYaoGUI:
    def __init__(self, root):
        self.root = root
        root.title("小六爻（马前课）排盘")
        root.geometry("850x650")
        root.resizable(True, True)
        
        # 选择起卦方式
        self.method = tk.StringVar(value="date")  # date 或 random
        frame_method = tk.LabelFrame(root, text="起卦方式", padx=10, pady=5)
        frame_method.pack(fill="x", padx=10, pady=5)
        tk.Radiobutton(frame_method, text="农历月日时起卦", variable=self.method, value="date", command=self.on_method_change).pack(side="left", padx=20)
        tk.Radiobutton(frame_method, text="随机三个数字（1~6）", variable=self.method, value="random", command=self.on_method_change).pack(side="left", padx=20)
        
        # 农历日期输入框架
        self.frame_date = tk.LabelFrame(root, text="农历日期与时辰", padx=10, pady=5)
        self.frame_date.pack(fill="x", padx=10, pady=5)
        # 年
        tk.Label(self.frame_date, text="年:").grid(row=0, column=0, padx=5)
        self.year_var = tk.StringVar()
        self.year_combo = ttk.Combobox(self.frame_date, textvariable=self.year_var, values=list(range(1900, 2101)), width=6)
        self.year_combo.grid(row=0, column=1, padx=5)
        self.year_combo.set(datetime.now().year)
        # 月
        tk.Label(self.frame_date, text="月:").grid(row=0, column=2, padx=5)
        self.month_var = tk.StringVar()
        self.month_combo = ttk.Combobox(self.frame_date, textvariable=self.month_var, values=list(range(1,13)), width=4)
        self.month_combo.grid(row=0, column=3, padx=5)
        self.month_combo.set(datetime.now().month)
        # 日
        tk.Label(self.frame_date, text="日:").grid(row=0, column=4, padx=5)
        self.day_var = tk.StringVar()
        self.day_combo = ttk.Combobox(self.frame_date, textvariable=self.day_var, values=list(range(1,32)), width=4)
        self.day_combo.grid(row=0, column=5, padx=5)
        self.day_combo.set(datetime.now().day)
        # 时辰
        tk.Label(self.frame_date, text="时辰:").grid(row=0, column=6, padx=5)
        shichen = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
        self.hour_var = tk.StringVar()
        self.hour_combo = ttk.Combobox(self.frame_date, textvariable=self.hour_var, values=shichen, width=4)
        self.hour_combo.grid(row=0, column=7, padx=5)
        self.hour_combo.set("子")
        # 当前时间按钮
        def set_current_time():
            try:
                zh = ZhDate.today()
                self.year_combo.set(zh.year)
                self.month_combo.set(zh.month)
                self.day_combo.set(zh.day)
                # 根据当前小时自动设置时辰
                hour = datetime.now().hour
                hour_map = {23:"子",0:"子",1:"丑",2:"丑",3:"寅",4:"寅",5:"卯",6:"卯",7:"辰",8:"辰",9:"巳",10:"巳",11:"午",12:"午",13:"未",14:"未",15:"申",16:"申",17:"酉",18:"酉",19:"戌",20:"戌",21:"亥",22:"亥"}
                self.hour_combo.set(hour_map[hour])
            except:
                messagebox.showwarning("提示", "无法自动获取农历，请手动输入。")
        tk.Button(self.frame_date, text="当前时间", command=set_current_time).grid(row=0, column=8, padx=10)
        
        # 随机数字输入框架（初始隐藏）
        self.frame_random = tk.LabelFrame(root, text="三个随机数字（每个1~6）", padx=10, pady=5)
        # 初始不显示
        self.num1_var = tk.StringVar(value="3")
        self.num2_var = tk.StringVar(value="3")
        self.num3_var = tk.StringVar(value="3")
        tk.Label(self.frame_random, text="数字1:").grid(row=0, column=0, padx=5)
        ttk.Combobox(self.frame_random, textvariable=self.num1_var, values=list(range(1,7)), width=4).grid(row=0, column=1, padx=5)
        tk.Label(self.frame_random, text="数字2:").grid(row=0, column=2, padx=5)
        ttk.Combobox(self.frame_random, textvariable=self.num2_var, values=list(range(1,7)), width=4).grid(row=0, column=3, padx=5)
        tk.Label(self.frame_random, text="数字3:").grid(row=0, column=4, padx=5)
        ttk.Combobox(self.frame_random, textvariable=self.num3_var, values=list(range(1,7)), width=4).grid(row=0, column=5, padx=5)
        
        # 起卦按钮
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        self.qi_gua_btn = tk.Button(btn_frame, text="开始起卦", command=self.qi_gua, bg="lightgreen", font=("黑体",12))
        self.qi_gua_btn.pack()
        
        # 结果显示区域
        self.result_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=30, font=("宋体",11))
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 初始化显示农历面板
        self.on_method_change()
    
    def on_method_change(self):
        """根据选择的起卦方式显示/隐藏对应的输入框"""
        if self.method.get() == "date":
            self.frame_date.pack(fill="x", padx=10, pady=5)
            self.frame_random.pack_forget()
        else:
            self.frame_date.pack_forget()
            self.frame_random.pack(fill="x", padx=10, pady=5)
    
    def qi_gua(self):
        """执行起卦并显示结果"""
        if self.method.get() == "date":
            # 农历日期起卦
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
            gua = xiaoliuyao_from_date(year, month, day, hour)
            # 显示信息
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"========== 小六爻（马前课）排盘 ==========\n")
            self.result_text.insert(tk.END, f"起卦方式：农历{year}年{month}月{day}日 {hour}时\n\n")
        else:
            # 随机数字起卦
            try:
                n1 = int(self.num1_var.get())
                n2 = int(self.num2_var.get())
                n3 = int(self.num3_var.get())
                if not (1 <= n1 <= 6 and 1 <= n2 <= 6 and 1 <= n3 <= 6):
                    raise ValueError
            except:
                messagebox.showerror("错误", "请输入1~6之间的整数")
                return
            gua = xiaoliuyao_from_numbers(n1, n2, n3)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"========== 小六爻（马前课）排盘 ==========\n")
            self.result_text.insert(tk.END, f"起卦方式：随机数字 {n1}、{n2}、{n3}\n\n")
        
        # 获取掌诀详解
        detail = GUA_DETAIL[gua]
        self.result_text.insert(tk.END, f"【掌诀】{gua}\n")
        self.result_text.insert(tk.END, f"【吉凶】{detail['吉凶']}\n")
        self.result_text.insert(tk.END, f"【五行】{detail['五行']}\n")
        self.result_text.insert(tk.END, f"【方位】{detail['方位']}\n")
        self.result_text.insert(tk.END, f"【断辞】\n{detail['断辞']}\n")
        self.result_text.insert(tk.END, "\n注：小六爻为速断法，仅供娱乐参考。")

# ======================== 主程序 ========================
if __name__ == "__main__":
    root = tk.Tk()
    app = XiaoLiuYaoGUI(root)
    root.mainloop()