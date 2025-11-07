#!/usr/bin/env python
# coding: utf-8

# In[1]:


# Cell 1: imports & settings
import os
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display

# Make plots show inline and be a good size
get_ipython().run_line_magic('matplotlib', 'inline')
plt.rcParams['figure.figsize'] = (10,6)


# In[5]:


data_dir = '.'
file_name = "promotions_stra.xlsx"
file_path = r'C:\Users\bhavy\Downloads\promotions_stra.xlsx'

# Check file exists
if not os.path.exists(file_path):
    raise FileNotFoundError(f"Excel file not found: {file_path}. Place the file there or edit data_dir/file_name.")
else:
    print("Found file:", file_path)


# In[6]:


# Cell 3: list sheet names
xls = pd.ExcelFile(file_path)
print("Sheets in Excel file:", xls.sheet_names)


# In[7]:


# Cell 4: read sheets
aff = pd.read_excel(file_path, sheet_name='affiliates')
part = pd.read_excel(file_path, sheet_name='partnerships')
ref = pd.read_excel(file_path, sheet_name='referral')

aff_promo = pd.read_excel(file_path, sheet_name='affiliates_promo_code')
part_promo = pd.read_excel(file_path, sheet_name='partnerships_promo_code')
ref_promo = pd.read_excel(file_path, sheet_name='referral_promo_code')

# Quick peek
print("Affiliates rows:", len(aff), "Partnerships rows:", len(part), "Referral rows:", len(ref))
display(aff.head())


# In[8]:


# Cell 5: label channels and merge with promo metadata
aff['channel'] = 'affiliates'
part['channel'] = 'partnerships'
ref['channel'] = 'referral'

aff_m = aff.merge(aff_promo, on='promo_code', how='left')
part_m = part.merge(part_promo, on='promo_code', how='left')
ref_m = ref.merge(ref_promo, on='promo_code', how='left')

df = pd.concat([aff_m, part_m, ref_m], ignore_index=True, sort=False)
print("Combined dataframe shape:", df.shape)
display(df.head())


# In[9]:


# Cell 6: convert types
df['platform_joining_date'] = pd.to_datetime(df.get('platform_joining_date'), errors='coerce')

numeric_cols = ['member_incentive_amount','min_funding_amount','min_spending_amount','revenue_1st_45_days','active_last_7_days']
for c in numeric_cols:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c], errors='coerce')

# Basic summary
display(df[numeric_cols].describe().T)


# In[10]:


# Cell 7: per-channel summary
members_by_channel = df.groupby('channel').agg(
    signups = ('member_id','nunique'),
    avg_revenue_45 = ('revenue_1st_45_days','mean'),
    median_revenue_45 = ('revenue_1st_45_days','median'),
    active_rate = ('active_last_7_days','mean')
).reset_index()

display(members_by_channel)

# Per-promo summary
promo_level = df.groupby(['channel','promo_code','promo_type']).agg(
    signups = ('member_id','nunique'),
    total_revenue = ('revenue_1st_45_days','sum'),
    avg_revenue = ('revenue_1st_45_days','mean'),
    median_revenue = ('revenue_1st_45_days','median'),
    avg_incentive = ('member_incentive_amount','mean'),
    active_rate = ('active_last_7_days','mean')
).reset_index()

# simple ROI-like metrics
promo_level['avg_incentive_filled'] = promo_level['avg_incentive'].fillna(0)
promo_level['net_gain_per_user'] = promo_level['avg_revenue'] - promo_level['avg_incentive_filled']
promo_level['roi_ratio'] = promo_level['avg_revenue'] / (promo_level['avg_incentive_filled'] + 1e-9)

display(promo_level.sort_values('signups', ascending=False).head(10))


# In[12]:


# Cell 9: Average revenue by channel
plt.figure()
plt.bar(members_by_channel['channel'], members_by_channel['avg_revenue_45'])
plt.title("Average Revenue in First 45 Days by Channel")
plt.ylabel("Avg Revenue")
plt.xlabel("Channel")
plt.grid(axis='y', alpha=0.2)
plt.show()

# Cell 10: incentive vs avg revenue (bubble = signups)
plt.figure()
sizes = (promo_level['signups'].fillna(0) + 1) * 10  # scale bubble
plt.scatter(promo_level['avg_incentive_filled'], promo_level['avg_revenue'], s=sizes, alpha=0.6)
plt.xlabel("Avg Incentive Amount")
plt.ylabel("Avg Revenue per User (45 days)")
plt.title("Avg Incentive vs Avg Revenue (bubble size = signups)")
plt.grid(True, alpha=0.2)
plt.show()

# Cell 11: Top 10 promos by ROI
top_by_roi = promo_level.sort_values('roi_ratio', ascending=False).head(10)
plt.figure()
plt.barh(top_by_roi['promo_code'].astype(str), top_by_roi['roi_ratio'])
plt.xlabel("ROI Ratio (avg_revenue / avg_incentive)")
plt.title("Top 10 Promotions by ROI Ratio")
plt.gca().invert_yaxis()
plt.show()

# Cell 12: avg revenue by promo_type & channel
ptype = df.groupby(['channel','promo_type']).agg(avg_revenue=('revenue_1st_45_days','mean'),
                                                 active_rate=('active_last_7_days','mean'),
                                                 signups=('member_id','nunique')).reset_index()
pivot_rev = ptype.pivot(index='channel', columns='promo_type', values='avg_revenue').fillna(0)
display(pivot_rev)
pivot_rev.plot(kind='bar', title="Average Revenue by Promo Type and Channel")
plt.ylabel("Avg Revenue")
plt.show()


# In[13]:


# Cell 13: quick filter - promos with > X signups
popular = promo_level[promo_level['signups'] > 50].sort_values('net_gain_per_user', ascending=False)
display(popular.head(20))


# In[ ]:




