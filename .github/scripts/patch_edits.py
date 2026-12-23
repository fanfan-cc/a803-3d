# -*- coding: utf-8 -*-
"""
一次性补丁（GitHub Actions 服务端执行）：按业主 2026-12-23 的修改意见更新 3D 模型 index.html
 1) 冰箱 / 洗碗机前方不设墙（打开原壁龛东侧墙体，补通铺地砖）
 2) 删除货架及“货架”标签
 3) 删除 3 根不存在的灰柱：主卧左墙、客厅北墙窗边、生活阳台洗衣机旁
 4) 删除主卧窗边两把休闲椅 + 圆几
 5) 次卧左上角、主卫转角、玄关转角 3 根柱子改成与墙体同色
"""
import io
import sys

P = "index.html"
h = io.open(P, encoding="utf-8").read()
if "wallColumns" in h:
    print("already patched, skip")
    sys.exit(0)


def cut(text, start, end, new):
    i = text.find(start)
    assert i >= 0 and text.count(start) == 1, "start anchor: " + start[:40]
    j = text.find(end, i)
    assert j >= 0, "end anchor: " + end[:40]
    return text[:i] + new + text[j + len(end):]


# 1) 冰箱 / 洗碗机前方不设墙 + 补地砖
old = "wall(5643.8, 5724.2, 4136.4, 6805.0);"
assert h.count(old) == 1
h = h.replace(old, "wall(5643.8, 5724.2, 5131.5, 6805.0);", 1)
old = "  [4975.4, 4136.4, 5643.8, 5036],   // 洗碗机 / 冰箱 壁龛"
assert h.count(old) == 1
h = h.replace(old, old + "\n  [5643.8, 4136.4, 5724.2, 5131.5], // 冰箱前原墙体位置（现开敞，补通铺地砖）", 1)

# 2) 柱子：保留 2 根灰柱，3 根改墙色，删除 3 根
new_cols = """const COL_H = WALL_H + 0.04;
// 保留的灰色结构柱：次卧左下角、厨房与衣帽间之间外墙
const columns = [
  [2894.9, 3216.8, 3141.1, 3437.9],
  [5407.7, 6503.4, 5724.2, 6684.4],
];
// 与墙体同色的结构柱：次卧左上角、主卫转角、玄关转角（按业主确认：做成同色）
const wallColumns = [
  [2894.9, 1457.9, 3136.2, 1744.4],
  [2377.3, 3437.9, 2628.6, 3734.4],
  [7940.5, 5483.3, 8111.4, 5729.6],
];
const matCol = M(PAL.col, { r: 0.9 });
const LIMESTONE_COL = [6523.3, 3221.8, 6799.7, 3538.4];     // 客厅独立柱：莱姆石满贴
columns.forEach(c => B(c[0], c[1], c[2], c[3], COL_H, matCol, 0));
wallColumns.forEach(c => solidWall(c[0], c[2], c[1], c[3])); // 与墙体同材质同高（含压顶），视觉上并入墙体
"""
h = cut(h, "const COL_H = WALL_H + 0.04;", "columns.forEach(c => { if (c !== LIMESTONE_COL) B(c[0], c[1], c[2], c[3], COL_H, matCol, 0); });", new_cols)

# 3) 主卧窗边休闲椅 + 圆几：整段删除
h = cut(h, "// 窗边休闲椅 ×2（45° 斜放）+ 圆几", "CYL(3225, 7120, 90, 0.16, M(PAL.green, { r: 0.9 }), 0.455, 20); // 绿植/摆件", "// 窗边休闲椅 + 圆几：按业主需求取消（不放家具）")

# 4) 货架：整段删除
h = cut(h, "/* ================= 货架（次卫外墙边的竖条置物架） ================= */", "  B(5495, 2905, 5575, 2965, 0.12, M(0xcdb58f, { r: 0.8 }), 0.925);\n}", "")

# 5) “货架”标签删除
old = ", ['货架', 5535, 3160, 1.42]"
assert h.count(old) == 1
h = h.replace(old, "", 1)

# 校验
assert "wallColumns" in h and "loungeChair" not in h and "货架" not in h and "5470, bx1 = 5600" not in h
io.open(P, "w", encoding="utf-8", newline="").write(h)
print("patched ok, chars:", len(h))
