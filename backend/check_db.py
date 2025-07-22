import sqlite3

# 连接数据库
conn = sqlite3.connect('novel_database.db')
cursor = conn.cursor()

# 获取所有表名
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("Current tables:")
for table in tables:
    print(f"  - {table[0]}")

# 检查是否存在agent_data表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='agent_data';")
agent_data_exists = cursor.fetchone()

print(f"\nAgent data table exists: {agent_data_exists is not None}")

# 检查是否存在agent_sessions表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='agent_sessions';")
agent_sessions_exists = cursor.fetchone()

print(f"Agent sessions table exists: {agent_sessions_exists is not None}")

conn.close()
