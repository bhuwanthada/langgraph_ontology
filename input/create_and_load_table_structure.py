import pandas as pd
import sqlite3

project_with_rfp_path = "projects_with_rfp.csv"
category_path = "category_with_lor.csv"
description_path = "description_with_risk_opportunity.csv"
combined_path = "infrastructure_projects_data.csv"
df = pd.read_csv(combined_path)

df1 = pd.read_csv(project_with_rfp_path)
df2 = pd.read_csv(category_path)
df3 = pd.read_csv(description_path)
project_df = df1[['p_id', 'Project', 'RFPDetail']].drop_duplicates()
category_df = df2[['c_id', 'p_id', 'LORCategory', 'Category', 'l1_category', 'l2_category']].drop_duplicates()
description_df = df3[['desc_id', 'c_id', 'RBSCategoryDescription', 'RiskOpportunity']].drop_duplicates()

project_df.to_csv("projects_with_rfp.csv", index=False)
category_df.to_csv("category_with_lor.csv", index=False)
description_df.to_csv("description_with_risk_opportunity.csv", index=False)

combined_df = pd.concat([df1, df2, df3], axis=1)
combined_df.to_csv(combined_path, index=False)


db_path = "../infrastructure.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Project (
    p_id INTEGER PRIMARY KEY,
    Project TEXT,
    RFPDetail TEXT
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Category (
    c_id INTEGER PRIMARY KEY,
    p_id INTEGER,
    LORCategory TEXT,
    Category TEXT,
    l1_category TEXT,
    l2_category TEXT,
    FOREIGN KEY (p_id) REFERENCES Project(p_id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS RBSDescription (
    desc_id INTEGER PRIMARY KEY,
    c_id INTEGER,
    RBSCategoryDescription TEXT,
    RiskOpportunity TEXT,
    FOREIGN KEY (c_id) REFERENCES Category(c_id)
);
""")

project_df.to_sql('Project', conn, if_exists='append', index=False)
category_df.to_sql('Category', conn, if_exists='append', index=False)
description_df.to_sql('RBSDescription', conn, if_exists='append', index=False)

conn.commit()
conn.close()

print(f"Data loaded successfully into SQLite database: {db_path}")