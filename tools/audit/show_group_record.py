import pandas as pd
x=pd.read_csv('catalog/analysis_group_register.csv').query("group_id=='precipitation_cross_product_validation'").iloc[0]
for k,v in x.items(): print(k,'=',v)
