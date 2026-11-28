# -*- coding: utf-8 -*-
"""业务五题 · Q1/Q3/Q4/Q5 配图生成（Q2 已有三张图）
数据：data/transactions.csv、data/bank_customers.csv（usecols 白名单，暗桩列不读取）
产出：02_业务五题/图/Q1_图1_*.png、Q3_图1_*.png、Q4_图1_*.png、Q5_图1_*.png
教学演示虚构数据，非真实统计。"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'STHeiti']
plt.rcParams['axes.unicode_minus'] = False

BASE = r'c:\Users\Seraphina\Desktop\lesson11-patterns\lesson11-pattern_提交包'
OUT = os.path.join(BASE, '02_业务五题', '图')
os.makedirs(OUT, exist_ok=True)

BG = '#0f1828'
CARD = '#182238'
TXT = '#e8eef8'
SUB = '#9fb0c8'
GRID = '#2a3a58'
RED = '#e06c5f'
GOLD = '#f0b849'
GREEN = '#4ac97e'
CYAN = '#2dd4e8'
BLUE = '#5b8ff9'

tx = pd.read_csv(os.path.join(BASE, 'data', 'transactions.csv'), usecols=[
    'txn_id', 'customer_id', 'txn_hour', 'amount', 'channel', 'merchant_type'])
cu = pd.read_csv(os.path.join(BASE, 'data', 'bank_customers.csv'), usecols=[
    'customer_id', 'age', 'city', 'balance', 'loan_flag', 'overdue_count', 'risk_level'])

CITY_ORDER = ['大理', '昭通', '昆明', '曲靖', '玉溪', '红河']


def style_ax(ax, title=None, ylabel=None):
    ax.set_facecolor(CARD)
    if title:
        ax.set_title(title, color=TXT, fontsize=13, pad=10)
    if ylabel:
        ax.set_ylabel(ylabel, color=SUB, fontsize=10.5)
    ax.tick_params(colors=TXT, labelsize=10.5)
    ax.grid(axis='y', color=GRID, linestyle='--', alpha=0.6)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color(GRID)


def footnote(fig):
    fig.text(0.99, 0.012, '教学演示虚构数据，非真实统计', ha='right', color='#5a6c8a', fontsize=9)


# ================= Q1：联名卡客群 =================
basket = tx.groupby(['customer_id', 'merchant_type']).size().unstack(fill_value=0).astype(bool)
basket = basket.join(cu.set_index('customer_id')[['city']], how='left')
two = basket['娱乐'] & basket['购物']
three = two & basket['转账']
c2 = basket.loc[two, 'city'].value_counts().reindex(CITY_ORDER).fillna(0).astype(int)
c3 = basket.loc[three, 'city'].value_counts().reindex(CITY_ORDER).fillna(0).astype(int)

fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.0), facecolor=BG,
                         gridspec_kw={'width_ratios': [1.55, 1]})
ax = axes[0]; style_ax(ax, 'Q1 六城目标客群：蓝=两共现 54 户，金=三共现 20 户', '客户数（户）')
x = range(len(CITY_ORDER)); w = 0.38
b1 = ax.bar([i - w / 2 for i in x], c2.values, width=w, color=BLUE, label='娱乐×购物（两共现）54 户')
b2 = ax.bar([i + w / 2 for i in x], c3.values, width=w, color=GOLD, label='娱乐×购物×转账（三共现）20 户')
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.25, f'{int(b.get_height())}',
                ha='center', color=TXT, fontsize=10.5)
ax.set_xticks(list(x)); ax.set_xticklabels(CITY_ORDER)
ax.set_ylim(0, max(c2.values) + 3)
ax.text(0.02, 0.95, 'support：两共现 54/199 = 0.2714\n三共现 20/199 = 0.1005',
        transform=ax.transAxes, va='top', color=CYAN, fontsize=10,
        bbox=dict(boxstyle='round,pad=0.4', fc=BG, ec=CYAN, alpha=0.85))

ax = axes[1]; style_ax(ax, '强规则 lift：联名卡组合高于随机基线', 'lift')
rules = ['{娱乐}→{购物}', '{娱乐,转账}→{购物}']
lifts = [1.2449, 1.3196]
cols = [BLUE, GOLD]
bars = ax.barh(rules, lifts, color=cols, height=0.45)
for b, v in zip(bars, lifts):
    ax.text(v + 0.008, b.get_y() + b.get_height() / 2, f'{v:.4f}', va='center', color=TXT,
            fontsize=11, fontweight='bold')
ax.axvline(1.0, color=RED, linestyle='--', linewidth=1.2)
ax.text(1.008, 1.62, '随机基线 lift=1', color=RED, fontsize=9.5)
ax.set_xlim(0.9, 1.38); ax.set_ylim(-0.6, 1.75)
fig.tight_layout(rect=[0, 0.03, 1, 1]); footnote(fig)
fig.savefig(os.path.join(OUT, 'Q1_图1_联名卡客群六城与lift.png'), dpi=160, facecolor=BG)
plt.close(fig)

# ================= Q3：昼夜与凌晨大额 =================
tx['is_evening'] = tx['txn_hour'] >= 19
day = tx[~tx['is_evening']]; night = tx[tx['is_evening']]
hour_cnt = tx['txn_hour'].value_counts().reindex(range(0, 24)).fillna(0).astype(int)
top10 = tx.nlargest(10, 'amount')

fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.0), facecolor=BG)
ax = axes[0, 0]; style_ax(ax, 'Q3 昼夜结构：绿=白天、金=夜间（笔数 26.6%、金额 19.9%）', '占比（%）')
labs = ['交易笔数', '交易金额']
dvals = [73.4, 80.1]
nvals = [26.6, 19.9]
xx = range(2); w = 0.34
b1 = ax.bar([i - w / 2 for i in xx], dvals, width=w, color=GREEN, label='白天（<19 时）778 笔')
b2 = ax.bar([i + w / 2 for i in xx], nvals, width=w, color=GOLD, label='夜间（≥19 时）282 笔')
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f'{b.get_height():.1f}%',
                ha='center', color=TXT, fontsize=10.5)
ax.set_xticks(list(xx)); ax.set_xticklabels(labs); ax.set_ylim(0, 95)

ax = axes[0, 1]; style_ax(ax, 'Q3 笔均：夜间比白天低 31.7%', '笔均金额（元）')
vals = [day['amount'].mean(), night['amount'].mean()]
bars = ax.bar(['白天', '夜间'], vals, color=[GREEN, GOLD], width=0.45)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 40, f'{v:,.2f}', ha='center', color=TXT,
            fontsize=11, fontweight='bold')
ax.set_ylim(0, 2300)
ax.text(0.5, 0.72, '夜间笔均 / 白天笔均 = 0.683\n（低 31.7%）', transform=ax.transAxes,
        ha='center', color=CYAN, fontsize=10,
        bbox=dict(boxstyle='round,pad=0.4', fc=BG, ec=CYAN, alpha=0.85))

ax = axes[1, 0]; style_ax(ax, 'Q3 全天时段分布：19–21 时为晚间高峰', '交易笔数')
hours = list(range(24)); colors = [GOLD if h >= 19 else (RED if 1 <= h <= 4 else BLUE) for h in hours]
bars = ax.bar(hours, hour_cnt.reindex(hours).values, color=colors, width=0.72)
for h in (19, 20, 21):
    v = int(hour_cnt.get(h, 0))
    ax.text(h, v + 2.5, f'{v}', ha='center', color=TXT, fontsize=10, fontweight='bold')
ax.set_xticks(hours); ax.set_xticklabels([str(h) for h in hours], fontsize=8.5)
ax.set_ylim(0, 125)
ax.text(0.02, 0.95, '金色：夜间 ≥19 时（282 笔）\n红色：凌晨 1–4 时（大额 TOP10 全部落在此）',
        transform=ax.transAxes, va='top', color=TXT, fontsize=9.5,
        bbox=dict(boxstyle='round,pad=0.4', fc=BG, ec=GOLD, alpha=0.85))

ax = axes[1, 1]; style_ax(ax, 'Q3 大额 TOP10：10/10 在凌晨 1–4 时', '笔数')
th = top10['txn_hour'].value_counts().reindex([1, 2, 3, 4]).fillna(0).astype(int)
bars = ax.bar(['1 时', '2 时', '3 时', '4 时'], th.values, color=RED, width=0.5)
for b, v in zip(bars, th.values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f'{v}', ha='center', color=TXT,
            fontsize=11, fontweight='bold')
ax.set_ylim(0, 7)
ax.text(0.5, 0.98, '渠道：网银 7 笔 / APP 3 笔\n商户：转账 5 笔 / 购物 5 笔\n≥19 时大额交易 0 笔',
        transform=ax.transAxes, ha='center', va='top', color=GOLD, fontsize=9.5,
        bbox=dict(boxstyle='round,pad=0.45', fc=BG, ec=GOLD, alpha=0.85))
fig.tight_layout(rect=[0, 0.025, 1, 1]); footnote(fig)
fig.savefig(os.path.join(OUT, 'Q3_图1_昼夜对比与凌晨大额.png'), dpi=160, facecolor=BG)
plt.close(fig)

# ================= Q4：APP 渠道画像 =================
ch = tx.groupby('channel')['amount'].agg(['count', 'sum', 'mean'])
ch = ch.sort_values('count', ascending=False)
ev = tx.groupby('channel')['is_evening'].agg(['sum', 'mean'])
app_ev = tx[(tx['channel'] == 'APP') & tx['is_evening']]['merchant_type'].value_counts()
app_all = tx[tx['channel'] == 'APP']['merchant_type'].value_counts()
ct_all = tx[tx['channel'] == '柜台']['merchant_type'].value_counts()

fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.0), facecolor=BG)
ax = axes[0, 0]; style_ax(ax, 'Q4 渠道笔数：APP 313 笔占 29.5% 居首', '交易笔数')
names = ch.index.tolist(); vals = ch['count'].values
cols = [GOLD if n == 'APP' else BLUE for n in names]
bars = ax.bar(names, vals, color=cols, width=0.55)
for b, n, v in zip(bars, names, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 5, f'{v}\n({v / len(tx) * 100:.1f}%)',
            ha='center', color=TXT, fontsize=10)
ax.set_ylim(0, 380)

ax = axes[0, 1]; style_ax(ax, 'Q4 晚间（≥19 时）占比：APP 37.4% 明显最高', '晚间占比（%）')
order = ['APP', 'ATM', '网银', '柜台']
ratios = [ev.loc[c, 'mean'] * 100 for c in order]
cols = [GOLD if c == 'APP' else BLUE for c in order]
bars = ax.bar(order, ratios, color=cols, width=0.55)
for b, v in zip(bars, ratios):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.7, f'{v:.1f}%', ha='center', color=TXT,
            fontsize=10.5, fontweight='bold')
ax.axhline(26.6, color=RED, linestyle='--', linewidth=1.2)
ax.text(3.35, 27.2, '全渠道 26.6%', color=RED, fontsize=9.5, ha='right')
ax.set_ylim(0, 45)

ax = axes[1, 0]; style_ax(ax, 'Q4 APP 晚间商户结构：购物 37、娱乐 35 领跑', '交易笔数')
bars = ax.bar(app_ev.index.tolist(), app_ev.values, color=CYAN, width=0.55)
for b, v in zip(bars, app_ev.values):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f'{v}', ha='center', color=TXT, fontsize=10.5)
ax.set_ylim(0, max(app_ev.values) + 7)

ax = axes[1, 1]; style_ax(ax, 'Q4 全天商户 TOP3：APP 偏购物娱乐，柜台偏缴费刚需', '交易笔数')
tops = ['超市', '购物', '娱乐', '餐饮', '缴费']
app_v = [int(app_all.get(m, 0)) for m in tops]
ct_v = [int(ct_all.get(m, 0)) for m in tops]
xx = range(len(tops)); w = 0.38
b1 = ax.bar([i - w / 2 for i in xx], app_v, width=w, color=GOLD, label='APP')
b2 = ax.bar([i + w / 2 for i in xx], ct_v, width=w, color=GREEN, label='柜台')
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f'{int(b.get_height())}',
                ha='center', color=TXT, fontsize=9.5)
ax.set_xticks(list(xx)); ax.set_xticklabels(tops); ax.set_ylim(0, 100)
ax.legend(facecolor=CARD, edgecolor=GRID, labelcolor=TXT, fontsize=9.5)
fig.tight_layout(rect=[0, 0.025, 1, 1]); footnote(fig)
fig.savefig(os.path.join(OUT, 'Q4_图1_APP渠道画像.png'), dpi=160, facecolor=BG)
plt.close(fig)

# ================= Q5：高余额客群分层 =================
bands = ['<5万', '5-10万', '10-15万', '15-20万', '20万+']
bcount = [int((cu['balance'] < 50000).sum()),
          int(((cu['balance'] >= 50000) & (cu['balance'] < 100000)).sum()),
          int(((cu['balance'] >= 100000) & (cu['balance'] < 150000)).sum()),
          int(((cu['balance'] >= 150000) & (cu['balance'] < 200000)).sum()),
          int((cu['balance'] >= 200000).sum())]
rich = cu[cu['balance'] >= 200000]
r_loan = rich[rich['loan_flag'] == 1]['balance']
r_non = rich[rich['loan_flag'] == 0]['balance']

fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.0), facecolor=BG,
                         gridspec_kw={'width_ratios': [1.3, 1.05, 1]})
ax = axes[0]; style_ax(ax, 'Q5 余额五档人数：20 万+ 117 人（58.5%）', '客户数（人）')
cols = [BLUE] * 4 + [GOLD]
bars = ax.bar(bands, bcount, color=cols, width=0.6)
for b, v in zip(bars, bcount):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f'{v}', ha='center', color=TXT,
            fontsize=10.5, fontweight='bold')
ax.set_ylim(0, 135)

ax = axes[1]; style_ax(ax, 'Q5 高余额档内平均余额：两类几乎无差异', '平均余额（万元）')
vals = [r_loan.mean() / 10000, r_non.mean() / 10000]
bars = ax.bar(['信贷型\n59 人', '非信贷型\n58 人'], vals, color=[RED, GREEN], width=0.5)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f'{v:.2f} 万', ha='center', color=TXT,
            fontsize=10.5, fontweight='bold')
ax.set_ylim(0, 43)
ax.text(0.5, 0.96, '差 5,285 元（1.5%）\n高余额 ≠ 高价值', transform=ax.transAxes,
        ha='center', va='top', color=GOLD, fontsize=10,
        bbox=dict(boxstyle='round,pad=0.4', fc=BG, ec=GOLD, alpha=0.85))

ax = axes[2]; ax.set_facecolor(CARD)
n_loan = int((rich['loan_flag'] == 1).sum()); n_non = len(rich) - n_loan
ax.pie([n_loan, n_non], colors=[RED, GREEN], startangle=90,
       wedgeprops=dict(width=0.38, edgecolor=BG),
       autopct=lambda p: f'{p:.1f}%', textprops=dict(color=TXT, fontsize=11))
ax.text(0, 0, f'{len(rich)} 人\n高余额档', ha='center', va='center', color=TXT,
        fontsize=14, fontweight='bold')
ax.set_title('Q5 高余额档信贷持有：59 / 117 = 50.4%', color=TXT, fontsize=12.5, pad=10)
ax.text(0, -1.35, '信贷型 59 人（红）｜非信贷型 58 人（绿）', ha='center', color=SUB, fontsize=9.5)
fig.tight_layout(rect=[0, 0.03, 1, 1]); footnote(fig)
fig.savefig(os.path.join(OUT, 'Q5_图1_高余额客群分层.png'), dpi=160, facecolor=BG)
plt.close(fig)

print('saved:')
for f in sorted(os.listdir(OUT)):
    if f.endswith('.png'):
        print(' ', f)
print('\nQ1 两共现:', int(two.sum()), '三共现:', int(three.sum()))
print('Q3 夜间:', len(night), f"{len(night)/len(tx)*100:.1f}%", '金额占比', f"{night['amount'].sum()/tx['amount'].sum()*100:.1f}%")
print('Q4 APP:', int(ch.loc['APP', 'count']), '晚间占比', f"{ev.loc['APP','mean']*100:.1f}%")
print('Q5 高余额:', len(rich), '信贷', n_loan, f'{n_loan/len(rich)*100:.1f}%')
