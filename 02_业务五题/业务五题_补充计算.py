# -*- coding: utf-8 -*-
"""业务五题补充计算（homework/04_业务五题）
从 data/transactions.csv 与 data/bank_customers.csv 计算答题所需数字。
纪律：不读取、不使用暗桩列 is_fraud / is_default（第10-11课纪律延续）。
教学演示虚构数据，非真实统计。"""
import pandas as pd

tx = pd.read_csv('data/transactions.csv', usecols=[
    'txn_id', 'customer_id', 'txn_date', 'txn_hour', 'amount', 'channel', 'merchant_type'])
cu = pd.read_csv('data/bank_customers.csv', usecols=[
    'customer_id', 'age', 'city', 'balance', 'loan_flag', 'overdue_count', 'risk_level'])

# 客户级布尔篮子（同上午 01 号脚本链条）
basket = tx.groupby(['customer_id', 'merchant_type']).size().unstack(fill_value=0).astype(bool)
basket = basket.join(cu.set_index('customer_id')[['city']], how='left')

print('【Q1 联名营销客群】')
m = basket['娱乐'] & basket['购物']
print(f'娱乐×购物 共现客户: {m.sum()} 户')
m3 = m & basket['转账']
print(f'娱乐×购物×转账 三共现客户: {m3.sum()} 户')
print('三共现客户城市分布:')
print(basket.loc[m3, 'city'].value_counts().to_string())

print('\n【Q2 高风险档画像】')
hi = cu[cu['risk_level'] == '高']
print(f'高风险档客户: {len(hi)} 人')
print('高风险档城市分布:')
print(hi['city'].value_counts().to_string())
print(f'高风险档信贷持有率: {(hi["loan_flag"]==1).sum()}/{len(hi)} = {(hi["loan_flag"]==1).mean():.4f}')
print(f'高风险档逾期率: {(hi["overdue_count"]>0).sum()}/{len(hi)} = {(hi["overdue_count"]>0).mean():.4f}')
print(f'高风险档平均逾期次数: {hi["overdue_count"].mean():.2f}')
od = cu[cu['overdue_count'] > 0]
print(f'逾期客户(overdue_count>0): {len(od)} 人')
print(f'逾期客户中风险等级分布: {od["risk_level"].value_counts().to_dict()}')
print(f'高风险档中逾期人数: {((cu["risk_level"]=="高") & (cu["overdue_count"]>0)).sum()}')

print('\n【Q3 夜间 vs 白天】')
tx['is_evening'] = tx['txn_hour'] >= 19
dn = tx.groupby('is_evening')['amount'].agg(['count', 'sum', 'mean'])
print('白天(<19时) vs 夜间(≥19时):')
print(dn.round(2).to_string())
print(f'夜间笔数占比: {tx["is_evening"].mean():.4f} | 夜间金额占比: {tx[tx["is_evening"]]["amount"].sum()/tx["amount"].sum():.4f}')
top10 = tx.nlargest(10, 'amount')
print('大额TOP10 时段分布:', top10['txn_hour'].value_counts().sort_index().to_dict())
print('大额TOP10 渠道分布:', top10['channel'].value_counts().to_dict())
print('大额TOP10 商户分布:', top10['merchant_type'].value_counts().to_dict())

print('\n【Q4 渠道画像（APP vs 柜台）】')
print('各渠道笔数/金额/笔均:')
ch = tx.groupby('channel')['amount'].agg(['count', 'sum', 'mean'])
print(ch.round(2).to_string())
tx['is_evening'] = tx['txn_hour'] >= 19
print('\n各渠道晚间(≥19时)笔数与占比:')
ev = tx.groupby('channel')['is_evening'].agg(['sum', 'mean'])
print(ev.round(4).to_string())
print('\nAPP 晚间交易的商户类别分布:')
app_ev = tx[(tx['channel'] == 'APP') & tx['is_evening']]
print(app_ev['merchant_type'].value_counts().to_string())
print(f'APP 笔均: {tx[tx["channel"]=="APP"]["amount"].mean():.2f} | 柜台笔均: {tx[tx["channel"]=="柜台"]["amount"].mean():.2f}')
print('\nAPP 商户类别 TOP3:')
print(tx[tx['channel'] == 'APP']['merchant_type'].value_counts().head(3).to_string())
print('柜台 商户类别 TOP3:')
print(tx[tx['channel'] == '柜台']['merchant_type'].value_counts().head(3).to_string())

print('\n【Q5 高余额客群】')
rich = cu[cu['balance'] >= 200000]
print(f'余额≥20万客户: {len(rich)} 人')
print(f'其中信贷客户(loan_flag=1): {(rich["loan_flag"]==1).sum()} 人 = {(rich["loan_flag"]==1).mean():.4f}')
print(f'全行信贷客户: {(cu["loan_flag"]==1).sum()} 人')
print(f'高余额客户中逾期人数: {(rich["overdue_count"]>0).sum()} 人 = {(rich["overdue_count"]>0).mean():.4f}')
print(f'高余额档内 信贷型平均余额: {rich[rich["loan_flag"]==1]["balance"].mean():.2f} '
      f'| 非信贷型平均余额: {rich[rich["loan_flag"]==0]["balance"].mean():.2f}')
print(f'高余额客群 56岁以上（与看板同口径）: {(rich["age"]>=56).sum()} 人')

print('\n【教学演示虚构数据，非真实统计】')
